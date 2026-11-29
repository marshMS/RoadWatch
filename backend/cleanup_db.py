
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.db import transaction
from core.models import Incident

User = get_user_model()


def show_counts():
    print("\n--- Database Status ---")
    print(f"Users:     {User.objects.count()}")
    print(f"Incidents: {Incident.objects.count()}")


def confirm_delete(message):
    return input(f"{message} (y/n): ").strip().lower() == "y"


def main():
    while True:
        print("\n====== RoadWatch Database Cleanup ======")
        print("1. Delete all incidents")
        print("2. Delete all user accounts")
        print("3. Delete incidents and users")
        print("4. Show database counts")
        print("0. Exit")

        choice = input("\nChoose: ").strip()

        if choice == "1":
            if confirm_delete(f"Delete {Incident.objects.count()} incidents?"):
                Incident.objects.all().delete()
                print("Incidents deleted.")

        elif choice == "2":
            if confirm_delete(f"Delete {User.objects.count()} users?"):
                User.objects.all().delete()
                print("Users deleted.")

        elif choice == "3":
            show_counts()
            if confirm_delete("Delete ALL incidents and users?"):
                with transaction.atomic():
                    Incident.objects.all().delete()
                    User.objects.all().delete()
                print("Incidents and users deleted.")

        elif choice == "4":
            show_counts()

        elif choice == "0":
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
