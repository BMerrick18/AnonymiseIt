use std::io::{BufRead, BufReader, Write};
use std::path::{Path, PathBuf};
use std::process::{Child, ChildStdin, ChildStdout, Command, Stdio};
use std::sync::{Mutex, MutexGuard};

use serde_json::Value;

const ENGINE_UNAVAILABLE_MESSAGE: &str =
    "Python 3.12 is missing, or the engine could not start.";

// Holds the running Python engine so later tickets can send it JSON messages.
pub struct EngineProcess {
    child: Mutex<Option<Child>>,
    stdin: Mutex<Option<ChildStdin>>,
    stdout: Mutex<Option<BufReader<ChildStdout>>>,
    tokenizer: Mutex<Option<String>>,
    model: Mutex<Option<String>>,
    conversation: Mutex<()>,
}

impl EngineProcess {
    // Creates empty engine state for app startup.
    pub fn new() -> Self {
        Self {
            child: Mutex::new(None),
            stdin: Mutex::new(None),
            stdout: Mutex::new(None),
            tokenizer: Mutex::new(None),
            model: Mutex::new(None),
            conversation: Mutex::new(()),
        }
    }
}

// Adds the window start-error sentence in front of a specific start failure.
fn with_engine_unavailable_message(detail: String) -> String {
    format!("{ENGINE_UNAVAILABLE_MESSAGE} {detail}")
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

// Locks the anonymise conversation so the next call waits for this write-then-read.
fn lock_engine_conversation(engine: &EngineProcess) -> Result<MutexGuard<'_, ()>, String> {
    engine
        .conversation
        .lock()
        .map_err(|error| error.to_string())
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

// Checks that the local .venv Python is version 3.12.
fn require_python_312() -> Result<(), String> {
    let python = venv_python(&repo_root());
    if !python.is_file() {
        return Err("local .venv Python was not found".to_string());
    }

    let mut command = Command::new(&python);
    command.args([
        "-c",
        "import sys; print(sys.version_info[0], sys.version_info[1])",
    ]);
    hide_engine_console(&mut command);

    let output = command
        .output()
        .map_err(|error| format!("could not check the Python version: {error}"))?;
    if !output.status.success() {
        return Err("could not check the Python version".to_string());
    }

    let version = String::from_utf8_lossy(&output.stdout);
    if version.trim() != "3 12" {
        return Err(format!(
            "local .venv Python is {}, not 3.12",
            version.trim()
        ));
    }
    Ok(())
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

// Reads whether the ready message says a named file is present or missing.
fn file_state(
    ready: &Value,
    field: &str,
    child: &mut Child,
    missing_message: &str,
) -> Result<String, String> {
    match ready.get(field).and_then(Value::as_str) {
        Some("present") => Ok("present".to_string()),
        Some("missing") => Ok("missing".to_string()),
        _ => {
            abort_child(child);
            Err(missing_message.to_string())
        }
    }
}

// Reads whether the ready message says the tokenizer file is present.
fn tokenizer_state(ready: &Value, child: &mut Child) -> Result<String, String> {
    file_state(
        ready,
        "tokenizer",
        child,
        "engine ready message did not include tokenizer state",
    )
}

// Reads whether the ready message says the identifier model file is present.
fn model_state(ready: &Value, child: &mut Child) -> Result<String, String> {
    file_state(
        ready,
        "model",
        child,
        "engine ready message did not include model state",
    )
}

// Waits until the engine writes the ready JSON line.
fn wait_for_ready_line(
    child: &mut Child,
) -> Result<(BufReader<ChildStdout>, String, String), String> {
    let stdout = take_engine_stdout(child)?;
    let mut reader = BufReader::new(stdout);
    let ready_line = read_engine_line(&mut reader, child)?;
    let ready = parse_ready_message(ready_line.trim(), child)?;
    require_ready_type(&ready, child)?;
    let tokenizer = tokenizer_state(&ready, child)?;
    let model = model_state(&ready, child)?;
    Ok((reader, tokenizer, model))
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
    tokenizer: String,
    model: String,
) -> Result<Value, String> {
    *engine.stdin.lock().map_err(|error| error.to_string())? = Some(stdin);
    *engine.stdout.lock().map_err(|error| error.to_string())? = Some(reader);
    *engine
        .tokenizer
        .lock()
        .map_err(|error| error.to_string())? = Some(tokenizer.clone());
    *engine.model.lock().map_err(|error| error.to_string())? = Some(model.clone());
    *child_slot = Some(child);
    Ok(start_reply(tokenizer, model))
}

// Builds the start reply the window reads for tokenizer and model state.
fn start_reply(tokenizer: String, model: String) -> Value {
    serde_json::json!({ "tokenizer": tokenizer, "model": model })
}

// Returns the tokenizer and model state stored for an engine that is already running.
fn stored_start_state(engine: &EngineProcess) -> Result<Value, String> {
    let tokenizer = engine
        .tokenizer
        .lock()
        .map_err(|error| error.to_string())?
        .clone()
        .ok_or_else(|| "engine tokenizer state was not stored".to_string())?;
    let model = engine
        .model
        .lock()
        .map_err(|error| error.to_string())?
        .clone()
        .ok_or_else(|| "engine model state was not stored".to_string())?;
    Ok(start_reply(tokenizer, model))
}

// Starts the Python engine, then adds the window start-error sentence to any failure.
pub fn start_engine_process(engine: &EngineProcess) -> Result<Value, String> {
    start_engine_process_detail(engine).map_err(with_engine_unavailable_message)
}

// Starts the Python engine and waits until it writes the ready JSON line.
fn start_engine_process_detail(engine: &EngineProcess) -> Result<Value, String> {
    require_python_312()?;

    let mut child_slot = lock_engine_child(engine)?;
    if child_slot.is_some() {
        return stored_start_state(engine);
    }

    let mut child = spawn_engine_process()?;
    let (reader, tokenizer, model) = wait_for_ready_line(&mut child)?;
    let stdin = take_engine_stdin(&mut child)?;
    store_running_engine(
        engine,
        &mut child_slot,
        child,
        stdin,
        reader,
        tokenizer,
        model,
    )
}

// Writes one JSON request line to the running engine.
fn write_engine_request(engine: &EngineProcess, request: &Value) -> Result<(), String> {
    let mut stdin_slot = engine.stdin.lock().map_err(|error| error.to_string())?;
    let stdin = stdin_slot
        .as_mut()
        .ok_or_else(|| "engine stdin was not available".to_string())?;
    let mut line = request.to_string();
    line.push('\n');
    stdin
        .write_all(line.as_bytes())
        .map_err(|error| format!("could not send the anonymise request: {error}"))?;
    stdin
        .flush()
        .map_err(|error| format!("could not send the anonymise request: {error}"))
}

// Reads one JSON response line from the running engine.
fn read_engine_response(engine: &EngineProcess) -> Result<Value, String> {
    let mut stdout_slot = engine.stdout.lock().map_err(|error| error.to_string())?;
    let reader = stdout_slot
        .as_mut()
        .ok_or_else(|| "engine stdout was not available".to_string())?;
    let mut response_line = String::new();
    reader
        .read_line(&mut response_line)
        .map_err(|error| format!("could not read the anonymise result: {error}"))?;
    serde_json::from_str(response_line.trim())
        .map_err(|error| format!("engine anonymise result was not JSON: {error}"))
}

// Sends the paste to the Python engine and returns the anonymise result.
pub fn anonymise_paste(engine: &EngineProcess, text: &str) -> Result<Value, String> {
    start_engine_process(engine)?;
    let _conversation = lock_engine_conversation(engine)?;
    let request = serde_json::json!({ "type": "anonymise", "text": text });
    write_engine_request(engine, &request)?;
    read_engine_response(engine)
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
        if let Ok(mut tokenizer_slot) = engine.tokenizer.lock() {
            tokenizer_slot.take();
        }
        if let Ok(mut model_slot) = engine.model.lock() {
            model_slot.take();
        }
        if let Some(mut child) = child_slot.take() {
            abort_child(&mut child);
        }
    }
}
