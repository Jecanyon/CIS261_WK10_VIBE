#!/usr/bin/env python3
"""
Student Grade Calculator

Features:
- Manage student records (name, id, 3 test scores)
- Compute average and letter grade
- Display students in a formatted table
- Class statistics (highest, lowest, class average)
- Search by name (case-insensitive)
- Save/load records to/from student_grades.txt (pipe-delimited)
- Menu-driven with ESC to exit

"""
import sys
import os
import tty
import termios
from typing import List

DATA_FILE = 'student_grades.txt'


class Student:
    def __init__(self, name: str, sid: str, test1: float, test2: float, test3: float):
        self.name = name.strip()
        self.id = sid.strip()
        self.tests = [float(test1), float(test2), float(test3)]
        self.average = round(sum(self.tests) / 3.0, 2)
        self.grade = self._letter_grade()

    def _letter_grade(self) -> str:
        a = self.average
        if a >= 90:
            return 'A'
        if a >= 80:
            return 'B'
        if a >= 70:
            return 'C'
        if a >= 60:
            return 'D'
        else:
            return 'F'

    def to_line(self) -> str:
        return f"{self.name}|{self.id}|{self.tests[0]:.2f}|{self.tests[1]:.2f}|{self.tests[2]:.2f}|{self.average:.2f}|{self.grade}\n"

    @staticmethod
    def from_line(line: str):
        parts = line.strip().split('|')
        if len(parts) < 7:
            raise ValueError('Invalid record format')
        name, sid, t1, t2, t3, avg, grade = parts[:7]
        # Construct from tests; average and grade will be recalculated
        return Student(name, sid, float(t1), float(t2), float(t3))


def get_single_key() -> str:
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def load_records(filename: str) -> List[Student]:
    students = []
    if not os.path.exists(filename):
        print(f"Info: {filename} not found — starting with empty records.")
        return students
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    s = Student.from_line(line)
                    students.append(s)
                except Exception as e:
                    print(f"Warning: Skipping invalid line: {line}")
        print(f"Loaded {len(students)} record(s) from {filename}.")
    except Exception as e:
        print(f"Error loading {filename}: {e}")
    return students


def save_records(filename: str, students: List[Student]):
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            for s in students:
                f.write(s.to_line())
        print(f"Saved {len(students)} record(s) to {filename}.")
    except Exception as e:
        print(f"Error saving to {filename}: {e}")


def add_student_interactive(students: List[Student]):
    while True:
        print('\nEnter new student data (leave name empty to return to menu).')
        name = input('Name: ').strip()
        if not name:
            return
        sid = input('Student ID: ').strip()
        def get_score(prompt):
            while True:
                val = input(prompt).strip()
                try:
                    f = float(val)
                    if f < 0 or f > 100:
                        print('Enter a score between 0 and 100.')
                        continue
                    return f
                except ValueError:
                    print('Invalid number. Try again.')

        t1 = get_score('Test 1 score: ')
        t2 = get_score('Test 2 score: ')
        t3 = get_score('Test 3 score: ')
        student = Student(name, sid, t1, t2, t3)
        students.append(student)
        print(f"Added: {student.name} ({student.id}) — Avg: {student.average:.2f}, Grade: {student.grade}")
        again = input('Add another student? (y/N): ').strip().lower()
        if again != 'y':
            return


def display_students(students: List[Student]):
    if not students:
        print('No student records to display.')
        return
    header = f"{'Name':<20} | {'ID':<10} | {'Test1':>6} | {'Test2':>6} | {'Test3':>6} | {'Average':>7} | {'Grade':>5}"
    print('\n' + header)
    print('-' * len(header))
    for s in students:
        print(f"{s.name:<20} | {s.id:<10} | {s.tests[0]:6.2f} | {s.tests[1]:6.2f} | {s.tests[2]:6.2f} | {s.average:7.2f} | {s.grade:>5}")


def class_stats(students: List[Student]):
    if not students:
        print('No records for statistics.')
        return
    avgs = [s.average for s in students]
    highest = max(avgs)
    lowest = min(avgs)
    class_avg = round(sum(avgs) / len(avgs), 2)
    print(f"Class Highest Average: {highest:.2f}")
    print(f"Class Lowest Average:  {lowest:.2f}")
    print(f"Class Average:        {class_avg:.2f}")


def search_by_name(students: List[Student]):
    term = input('Enter name to search (case-insensitive): ').strip().lower()
    if not term:
        print('Empty search term.')
        return
    matches = [s for s in students if term in s.name.lower()]
    if not matches:
        print('No matches found.')
        return
    print(f"Found {len(matches)} match(es):")
    display_students(matches)


def main():
    students = load_records(DATA_FILE)
    menu = (
        '\nStudent Grade Calculator\n'
        'Press the number for an action or press ESC to exit.\n'
        '1 - Add new student record\n'
        '2 - Display all students\n'
        '3 - Class statistics\n'
        '4 - Search student by name\n'
        '5 - Save records now\n'
        '6 - Exit program\n'
    )

    while True:
        print(menu)
        print('Choose option (1-6) or press ESC:', end=' ', flush=True)
        ch = get_single_key()
        if not ch:
            continue
        if ord(ch) == 27:  # ESC
            print('\nESC detected — saving and exiting.')
            save_records(DATA_FILE, students)
            return
        print(ch)
        if ch == '1':
            add_student_interactive(students)
        elif ch == '2':
            display_students(students)
        elif ch == '3':
            class_stats(students)
        elif ch == '4':
            search_by_name(students)
        elif ch == '5':
            save_records(DATA_FILE, students)
        elif ch == '6':
            print('Exiting — saving records.')
            save_records(DATA_FILE, students)
            return
        else:
            print('Unrecognized option. Please choose 1-6 or press ESC.')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nInterrupted — saving records and exiting.')
        try:
            save_records(DATA_FILE, globals().get('students', []))
        except Exception:
            pass
        sys.exit(0)
