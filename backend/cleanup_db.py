
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.db import transaction
from maps.models import Incident
from django.db import transaction, connection

User = get_user_model()


def show_counts():
    print("\n--- Database Status ---")
    print(f"Users:     {User.objects.count()}")
    print(f"Incidents: {Incident.objects.count()}")

def delete_all_incidents():
    moderation_tables = [
        "moderation_aianalysis",
        "moderation_repairrecord",
        "moderation_review",
        "moderation_statushistory",
    ]

    with transaction.atomic():
        with connection.cursor() as cursor:
            for table in moderation_tables:
                cursor.execute(f"""
                    DELETE FROM {table}
                    WHERE incident_id IN (
                        SELECT id FROM maps_incident
                    )
                """)

        Incident.objects.all().delete()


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
                delete_all_incidents()
                print("Incidents deleted.")

        elif choice == "2":
            if confirm_delete(f"Delete {User.objects.count()} users?"):
                User.objects.all().delete()
                print("Users deleted.")

        elif choice == "3":
            show_counts()
            if confirm_delete("Delete ALL incidents and users?"):
                with transaction.atomic():
                    delete_all_incidents()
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
