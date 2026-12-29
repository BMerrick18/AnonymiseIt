mod engine;

use engine::{anonymise_paste, start_engine_process, stop_engine_process, EngineProcess};
use serde_json::Value;
use tauri::{Manager, RunEvent};

// Starts the Python engine for the open window.
#[tauri::command]
fn start_engine(engine: tauri::State<EngineProcess>) -> Result<String, String> {
    start_engine_process(&engine)
}

// Sends one paste to the Python engine and returns the anonymise result.
#[tauri::command]
fn anonymise(text: String, engine: tauri::State<EngineProcess>) -> Result<Value, String> {
    anonymise_paste(&engine, &text)
}

// Builds the Tauri window and keeps the engine process for this run.
#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .manage(EngineProcess::new())
        .invoke_handler(tauri::generate_handler![start_engine, anonymise])
        .build(tauri::generate_context!())
        .expect("error while running tauri application")
        .run(|app, event| {
            if let RunEvent::Exit = event {
                let engine = app.state::<EngineProcess>();
                stop_engine_process(&engine);
            }
        });
}
