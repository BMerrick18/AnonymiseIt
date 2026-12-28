// Prevents an extra console window on Windows in release builds.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

// Starts the desktop window.
fn main() {
    anonymise_it_lib::run()
}
