import tkinter as tk
from tkinter import messagebox
import random



class Queue:
    def __init__(self):
        self.items = []

    def is_empty(self):
        return len(self.items) == 0

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if not self.is_empty():
            return self.items.pop(0)
        return None

    def size(self):
        return len(self.items)

    def peek(self):
        if not self.is_empty():
            return self.items[0]
        return None



class PrintTask:
    def __init__(self, task_id, pages, arrival_time):

        if pages <= 0:
            raise ValueError(
                "La cantidad de páginas debe ser mayor a 0"
            )

        self.task_id = task_id
        self.pages = pages
        self.arrival_time = arrival_time

    def __str__(self):
        return (
            f"Trabajo {self.task_id} "
            f"- {self.pages} páginas"
        )



class Printer:
    def __init__(self, pages_per_minute):

        self.pages_per_minute = pages_per_minute
        self.current_task = None
        self.time_remaining = 0

    def tick(self):

        if self.current_task is not None:

            self.time_remaining -= 1

            if self.time_remaining <= 0:
                self.current_task = None

    def busy(self):
        return self.current_task is not None

    def start_next(self, new_task):

        self.current_task = new_task

        self.time_remaining = int(
            (new_task.pages * 60)
            / self.pages_per_minute
        )



class Simulator:
    def __init__(self, simulation_time):

        self.simulation_time = simulation_time

        self.printer = Printer(10)

        self.queue = Queue()

        self.waiting_times = []

        self.processed_jobs = 0

        self.max_queue_size = 0

        self.max_wait_time = 0

        self.max_wait_job = None

    def new_print_task(self):

        return random.randrange(1, 181) == 180

    def run(self):

        task_number = 1

        for current_second in range(self.simulation_time):

            # Llegada de trabajos
            if self.new_print_task():

                pages = random.randrange(1, 21)

                task = PrintTask(
                    task_number,
                    pages,
                    current_second
                )

                self.queue.enqueue(task)

                task_number += 1

                if self.queue.size() > self.max_queue_size:
                    self.max_queue_size = self.queue.size()

            if (
                not self.printer.busy()
                and not self.queue.is_empty()
            ):

                next_task = self.queue.dequeue()

                waiting_time = (
                    current_second
                    - next_task.arrival_time
                )

                self.waiting_times.append(waiting_time)

                self.processed_jobs += 1

                if waiting_time > self.max_wait_time:

                    self.max_wait_time = waiting_time

                    self.max_wait_job = (
                        next_task.task_id
                    )

                self.printer.start_next(next_task)

            self.printer.tick()

    def get_results(self):

        if len(self.waiting_times) > 0:

            average_wait = (
                sum(self.waiting_times)
                / len(self.waiting_times)
            )

        else:
            average_wait = 0

        results = {
            "processed_jobs": self.processed_jobs,
            "average_wait": round(average_wait, 2),
            "max_wait_time": self.max_wait_time,
            "max_wait_job": self.max_wait_job,
            "max_queue_size": self.max_queue_size
        }

        return results



class App:
    def __init__(self, root):

        self.root = root

        self.root.title(
            "Simulador de Cola de Impresión"
        )

        self.root.geometry("600x500")

        title = tk.Label(
            root,
            text="Simulador de Cola de Impresión",
            font=("Arial", 18, "bold")
        )

        title.pack(pady=20)

        label = tk.Label(
            root,
            text="Ingrese tiempo de simulación (segundos):",
            font=("Arial", 12)
        )

        label.pack()

        self.entry = tk.Entry(
            root,
            font=("Arial", 12)
        )

        self.entry.pack(pady=10)

        button = tk.Button(
            root,
            text="Iniciar Simulación",
            font=("Arial", 12),
            command=self.run_simulation
        )

        button.pack(pady=20)

        self.output = tk.Text(
            root,
            width=65,
            height=15,
            font=("Consolas", 11)
        )

        self.output.pack(pady=10)

    def run_simulation(self):

        self.output.delete(1.0, tk.END)

        try:

            simulation_time = int(
                self.entry.get()
            )

            if simulation_time <= 0:
                raise ValueError

            simulator = Simulator(
                simulation_time
            )

            simulator.run()

            results = simulator.get_results()

            text = (
                "===== RESULTADOS =====\n\n"
                f"Trabajos procesados: "
                f"{results['processed_jobs']}\n\n"

                f"Tiempo promedio de espera: "
                f"{results['average_wait']} segundos\n\n"

                f"Trabajo con mayor espera: "
                f"{results['max_wait_job']}\n\n"

                f"Mayor tiempo de espera: "
                f"{results['max_wait_time']} segundos\n\n"

                f"Tamaño máximo de cola: "
                f"{results['max_queue_size']}\n"
            )

            self.output.insert(
                tk.END,
                text
            )

        except ValueError:

            messagebox.showerror(
                "Error",
                "Ingrese un número válido"
            )



def run_tests():

    queue = Queue()

    queue.enqueue(1)
    queue.enqueue(2)
    queue.enqueue(3)

    assert queue.dequeue() == 1
    assert queue.dequeue() == 2
    assert queue.dequeue() == 3

    print("Prueba FIFO correcta")

    job = PrintTask(1, 5, 10)

    assert job.pages == 5

    printer = Printer(10)

    printer.start_next(job)

    assert printer.busy() is True

    print("Prueba Printer correcta")



if __name__ == "__main__":

    run_tests()

    root = tk.Tk()

    app = App(root)

    root.mainloop()