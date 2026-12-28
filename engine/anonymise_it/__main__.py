from anonymise_it.engine_process import run_engine_process


# Starts the engine process when Python loads this package as a program.
def main() -> None:
    run_engine_process()


if __name__ == "__main__":
    main()
