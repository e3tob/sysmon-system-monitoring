import os
import helpers


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_menu():
    nc = helpers.NEON_CYAN
    nb = helpers.NEON_BLUE
    w = helpers.WHITE
    bold = helpers.BOLD
    reset = helpers.RESET

    width = 54

    title_prefix = "  MAIN MENU "
    title_suffix = "— Select an operation to run"
    visible_title_len = len(title_prefix) + len(title_suffix)
    right_pad = max(0, width - visible_title_len)

    print(f"\n{nc}┌{'─' * width}┐{reset}")
    print(
        f"{nc}│{reset}  {nc}{bold}MAIN MENU{reset} "
        f"{nb}{title_suffix}{reset}{' ' * right_pad}{nc}│{reset}"
    )
    print(f"{nb}├{'─' * width}┤{reset}")

    options = [
        ("1", "Process Monitoring"),
        ("2", "System Information"),
        ("3", "Network Connections"),
        ("4", "Show Specific PID"),
        ("5", "Kill Process by PID"),
        ("6", "Show High-Usage Processes"),
        ("7", "Search Process by Name"),
        ("8", "Exit"),
    ]

    label_width = width - 8

    for num, label in options:
        print(
            f"{nb}│{reset}   {nc}{bold}[{num}]{reset}  {w}{label:<{label_width}}{reset}{nb}│{reset}"
        )

    print(f"{nc}└{'─' * width}┘{reset}")


def menu():
    helpers.enable_terminal_colors()

    while True:
        clear_screen()
        helpers.banner()
        print_menu()

        choice = input(
            f"\n{helpers.NEON_CYAN}{helpers.BOLD}sysmon > {helpers.RESET}"
        ).strip()

        if choice == "1":
            print()
            helpers.print_info("Loading Process Information...")
            helpers.add_proccess()
            helpers.load_proccess()
            helpers.print_success(
                "Saved to JSON inside the 'everything' folder on Desktop."
            )

        elif choice == "2":
            print()
            helpers.print_info("Loading System Information...")
            helpers.systeminfo_add()
            helpers.load_systeminfo()
            helpers.print_success(
                "Saved to JSON inside the 'everything' folder on Desktop."
            )

        elif choice == "3":
            print()
            helpers.print_info("Loading Network Connections...")
            helpers.add_connections()
            helpers.load_connections()
            helpers.print_success(
                "Saved to JSON inside the 'everything' folder on Desktop."
            )

        elif choice == "4":
            print(f"\n{helpers.NEON_CYAN}{helpers.BOLD}▸ Lookup by PID{helpers.RESET}")
            print(f"  {helpers.NEON_CYAN}[1]{helpers.RESET} Process Monitoring")
            print(f"  {helpers.NEON_CYAN}[2]{helpers.RESET} Network Connections")

            try:
                user_pid_choice = int(
                    input(f"{helpers.NEON_CYAN}{helpers.BOLD}[?]{helpers.RESET} Select an Option: ")
                )
                if user_pid_choice == 1:
                    helpers.serch_specefic_pid_for_proccess_monotiring()
                elif user_pid_choice == 2:
                    helpers.search_connections_by_pid()
                else:
                    helpers.print_warn("Invalid Choice!")
            except ValueError:
                helpers.print_warn("Please Enter a Valid Number!")

        elif choice == "5":
            print()
            helpers.kill_proccess_func()

        elif choice == "6":
            print()
            helpers.high_usage_process()

        elif choice == "7":
            print()
            helpers.search_proccess_by_name()

        elif choice == "8":
            print()
            helpers.print_info("Exiting SYSTEM MONITORING Tool...")
            break

        else:
            print()
            helpers.print_warn("Invalid Choice! Please Try Again.")

        input(
            f"\n{helpers.NEON_BLUE}Press Enter to return to the Main Menu...{helpers.RESET}"
        )


if __name__ == "__main__":
    menu()