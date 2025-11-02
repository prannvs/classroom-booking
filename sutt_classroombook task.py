import csv
import os
from typing import List, Set, Optional

class RoomNotFoundError(Exception):
    pass

class TimeslotAlreadyBookedError(Exception):
    pass

class RoomAlreadyExistsError(Exception):
    pass

class Room:
    
    def __init__(self, room_no: str, building: str, capacity: int):
        self.room_no = room_no
        self.building = building
        self.capacity = capacity
        self.booked_hours: Set[int] = set()
    
    def book_hour(self, hour: int) -> None:
        if hour < 0 or hour > 23:
            raise ValueError("Hour must be between 0 and 23")
        
        if hour in self.booked_hours:
            raise TimeslotAlreadyBookedError(
                f"Room {self.room_no} is already booked at {hour}:00"
            )
        
        self.booked_hours.add(hour)
    
    def is_available(self, hour: int) -> bool:
        return hour not in self.booked_hours
    
    def get_booked_hours_string(self) -> str:
        """Return booked hours as a semicolon-separated string."""
        if not self.booked_hours:
            return ""
        return ";".join(map(str, sorted(self.booked_hours)))
    
    def __str__(self) -> str:
        """String representation of the room."""
        booked = sorted(self.booked_hours) if self.booked_hours else "None"
        return (f"Room: {self.room_no} | Building: {self.building} | "
                f"Capacity: {self.capacity} | Booked Hours: {booked}")

class BookingSystem:
    def __init__(self, csv_file: str = "bookings_final_state.csv"):
        self.rooms: dict[str, Room] = {}
        self.csv_file = csv_file
        self.load_from_csv()
    
    def create_room(self, room_no: str, building: str, capacity: int) -> None:
        if room_no in self.rooms:
            raise RoomAlreadyExistsError(
                f"Room {room_no} already exists in the system"
            )
        
        self.rooms[room_no] = Room(room_no, building, capacity)
        print(f"Room {room_no} created successfully!")
    
    def book_room(self, room_no: str, hour: int) -> None:
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room {room_no} does not exist")
        
        self.rooms[room_no].book_hour(hour)
        print(f"Room {room_no} booked successfully for {hour}:00!")
    
    def find_rooms(self, building: Optional[str] = None, 
                   min_capacity: Optional[int] = None,
                   free_at_hour: Optional[int] = None) -> List[Room]:
        results = list(self.rooms.values())
        
        if building is not None:
            results = [r for r in results if r.building == building]
        
        if min_capacity is not None:
            results = [r for r in results if r.capacity >= min_capacity]
        
        if free_at_hour is not None:
            results = [r for r in results if r.is_available(free_at_hour)]
        
        return results
    
    def view_room(self, room_no: str) -> Room:
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room {room_no} does not exist")
        
        return self.rooms[room_no]
    
    def save_to_csv(self) -> None:
        try:
            with open(self.csv_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['room_no', 'building', 'capacity', 'booked_hours'])
                
                for room in self.rooms.values():
                    writer.writerow([
                        room.room_no,
                        room.building,
                        room.capacity,
                        room.get_booked_hours_string()
                    ])
            
            print(f"Data saved to {self.csv_file}")
        except Exception as e:
            print(f"Error saving to CSV: {e}")
    
    def load_from_csv(self) -> None:
        if not os.path.exists(self.csv_file):
            return
        
        try:
            with open(self.csv_file, 'r') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    room = Room(
                        row['room_no'],
                        row['building'],
                        int(row['capacity'])
                    )
                    
                    # Parse booked hours
                    if row['booked_hours']:
                        hours = row['booked_hours'].split(';')
                        room.booked_hours = set(int(h) for h in hours)
                    
                    self.rooms[room.room_no] = room
            
            print(f"Loaded {len(self.rooms)} rooms from {self.csv_file}")
        except Exception as e:
            print(f"Error loading from CSV: {e}")


def print_menu():
    print("\n" + "="*50)
    print("CLASSROOM BOOKING SYSTEM")
    print("="*50)
    print("1. Create a new room")
    print("2. Book a room")
    print("3. Find rooms")
    print("4. View room details")
    print("5. List all rooms")
    print("6. Exit")
    print("="*50)


def main():
    system = BookingSystem()
    
    while True:
        print_menu()
        choice = input("\nEnter your choice (1-6): ").strip()
        
        try:
            if choice == '1':
                print("\n--- CREATE NEW ROOM ---")
                room_no = input("Enter room number (e.g., NAB101): ").strip()
                building = input("Enter building name (e.g., NAB): ").strip()
                capacity = int(input("Enter capacity: ").strip())
                
                system.create_room(room_no, building, capacity)
            
            elif choice == '2':
                print("\n--- BOOK A ROOM ---")
                room_no = input("Enter room number: ").strip()
                hour = int(input("Enter hour (0-23): ").strip())
                
                system.book_room(room_no, hour)
            
            elif choice == '3':
                print("\n--- FIND ROOMS ---")
                print("Leave blank to skip a filter")
                
                building = input("Building name: ").strip() or None
                capacity_str = input("Minimum capacity: ").strip()
                min_capacity = int(capacity_str) if capacity_str else None
                hour_str = input("Free at hour (0-23): ").strip()
                free_at_hour = int(hour_str) if hour_str else None
                
                results = system.find_rooms(building, min_capacity, free_at_hour)
                
                if results:
                    print(f"\nFound {len(results)} room(s):")
                    for room in results:
                        print(f"  - {room}")
                else:
                    print("\nNo rooms found matching the criteria")
            
            elif choice == '4':
                print("\n--- VIEW ROOM DETAILS ---")
                room_no = input("Enter room number: ").strip()
                
                room = system.view_room(room_no)
                print(f"\n{room}")
            
            elif choice == '5':
                print("\n--- ALL ROOMS ---")
                if system.rooms:
                    for room in system.rooms.values():
                        print(f"  - {room}")
                else:
                    print("No rooms in the system")
            
            elif choice == '6':
                print("\n--- EXITING ---")
                system.save_to_csv()
                print("Thank you for using the Classroom Booking System!")
                break
            
            else:
                print("\nInvalid choice. Please enter a number between 1 and 6.")
        
        except RoomNotFoundError as e:
            print(f"\nError: {e}")
        except TimeslotAlreadyBookedError as e:
            print(f"\nError: {e}")
        except RoomAlreadyExistsError as e:
            print(f"\nError: {e}")
        except ValueError as e:
            print(f"\nInvalid input: {e}")
        except Exception as e:
            print(f"\nUnexpected error: {e}")


if __name__ == "__main__":
    main()
