use std::io::{BufRead, BufReader};
use std::path::{Path, PathBuf};
use std::process::{Child, ChildStdin, ChildStdout, Command, Stdio};
use std::sync::{Mutex, MutexGuard};

use serde_json::Value;

// Holds the running Python engine so later tickets can send it JSON messages.
pub struct EngineProcess {
    child: Mutex<Option<Child>>,
    stdin: Mutex<Option<ChildStdin>>,
    stdout: Mutex<Option<BufReader<ChildStdout>>>,
}

impl EngineProcess {
    // Creates empty engine state for app startup.
    pub fn new() -> Self {
        Self {
            child: Mutex::new(None),
            stdin: Mutex::new(None),
            stdout: Mutex::new(None),
        }
    }
}

// Returns the repository root used by local development.
fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .expect("src-tauri sits inside the repository root")
        .to_path_buf()
}

// Returns the local .venv Python that developers create for the engine.
fn venv_python(repo_root: &Path) -> PathBuf {
    if cfg!(windows) {
        repo_root.join(".venv").join("Scripts").join("python.exe")
    } else {
        repo_root.join(".venv").join("bin").join("python")
    }
}

// Stops a child process that failed during startup.
fn abort_child(child: &mut Child) {
    let _ = child.kill();
    let _ = child.wait();
}

// Locks the stored engine child, or reports a lock error.
fn lock_engine_child(engine: &EngineProcess) -> Result<MutexGuard<'_, Option<Child>>, String> {
    engine.child.lock().map_err(|error| error.to_string())
}

// Builds the command that starts the local Python engine.
fn engine_command() -> Command {
    let repo_root = repo_root();
    let python = venv_python(&repo_root);
    let engine_dir = repo_root.join("engine");

    let mut command = Command::new(&python);
    command
        .arg("-m")
        .arg("anonymise_it")
        .current_dir(&engine_dir)
        .env("PYTHONPATH", &engine_dir)
        .env("PYTHONUTF8", "1")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());

    hide_engine_console(&mut command);
    command
}

// Hides the engine console window on Windows.
fn hide_engine_console(command: &mut Command) {
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x08000000;
        command.creation_flags(CREATE_NO_WINDOW);
    }

    #[cfg(not(windows))]
    {
        let _ = command;
    }
}

// Starts the Python engine process with piped standard streams.
fn spawn_engine_process() -> Result<Child, String> {
    engine_command()
        .spawn()
        .map_err(|error| format!("could not start the Python engine: {error}"))
}

// Takes the piped stdout handle from the running engine.
fn take_engine_stdout(child: &mut Child) -> Result<ChildStdout, String> {
    match child.stdout.take() {
        Some(stdout) => Ok(stdout),
        None => {
            abort_child(child);
            Err("engine stdout was not piped".to_string())
        }
    }
}

// Reads one line from the engine stdout.
fn read_engine_line(
    reader: &mut BufReader<ChildStdout>,
    child: &mut Child,
) -> Result<String, String> {
    let mut ready_line = String::new();
    if let Err(error) = reader.read_line(&mut ready_line) {
        abort_child(child);
        return Err(format!("could not read the engine ready message: {error}"));
    }
    Ok(ready_line)
}

// Parses the engine ready line as JSON.
fn parse_ready_message(ready_line: &str, child: &mut Child) -> Result<Value, String> {
    match serde_json::from_str(ready_line) {
        Ok(ready) => Ok(ready),
        Err(error) => {
            abort_child(child);
            Err(format!("engine ready message was not JSON: {error}"))
        }
    }
}

// Checks that the parsed message is the ready type.
fn require_ready_type(ready: &Value, child: &mut Child) -> Result<(), String> {
    if ready.get("type").and_then(Value::as_str) != Some("ready") {
        abort_child(child);
        return Err("engine did not send a ready message".to_string());
    }
    Ok(())
}

// Waits until the engine writes the ready JSON line.
fn wait_for_ready_line(child: &mut Child) -> Result<BufReader<ChildStdout>, String> {
    let stdout = take_engine_stdout(child)?;
    let mut reader = BufReader::new(stdout);
    let ready_line = read_engine_line(&mut reader, child)?;
    let ready = parse_ready_message(ready_line.trim(), child)?;
    require_ready_type(&ready, child)?;
    Ok(reader)
}

// Takes the piped stdin handle from the running engine.
fn take_engine_stdin(child: &mut Child) -> Result<ChildStdin, String> {
    match child.stdin.take() {
        Some(stdin) => Ok(stdin),
        None => {
            abort_child(child);
            Err("engine stdin was not piped".to_string())
        }
    }
}

// Stores the running child and its standard streams in engine state.
fn store_running_engine(
    engine: &EngineProcess,
    child_slot: &mut Option<Child>,
    child: Child,
    stdin: ChildStdin,
    reader: BufReader<ChildStdout>,
) -> Result<(), String> {
    *engine.stdin.lock().map_err(|error| error.to_string())? = Some(stdin);
    *engine.stdout.lock().map_err(|error| error.to_string())? = Some(reader);
    *child_slot = Some(child);
    Ok(())
}

// Starts the Python engine and waits until it writes the ready JSON line.
pub fn start_engine_process(engine: &EngineProcess) -> Result<(), String> {
    let mut child_slot = lock_engine_child(engine)?;
    if child_slot.is_some() {
        return Ok(());
    }

    let mut child = spawn_engine_process()?;
    let reader = wait_for_ready_line(&mut child)?;
    let stdin = take_engine_stdin(&mut child)?;
    store_running_engine(engine, &mut child_slot, child, stdin, reader)
}

// Stops the Python engine when the window closes.
pub fn stop_engine_process(engine: &EngineProcess) {
    if let Ok(mut child_slot) = engine.child.lock() {
        if let Ok(mut stdin_slot) = engine.stdin.lock() {
            stdin_slot.take();
        }
        if let Ok(mut stdout_slot) = engine.stdout.lock() {
            stdout_slot.take();
        }
        if let Some(mut child) = child_slot.take() {
            abort_child(&mut child);
        }
    }
}
