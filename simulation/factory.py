import simpy

from simulation.component import Component
from simulation.operation import Operation
from simulation.machine import Machine


class Factory:

    def __init__(self, component_name, quantity):

        self.env = simpy.Environment()

        self.component_name = component_name
        self.quantity = quantity

        self.operations = []
        self.components = []

        self.create_components()

    # -------------------------------------------------

    def create_components(self):

        for i in range(1, self.quantity + 1):

            component = Component(i, self.component_name)

            self.components.append(component)

    # -------------------------------------------------

    def add_operation(
        self,
        operation_name,
        machines,
        processing_time,
        machine_condition,
        recovery_mode
    ):

        operation = Operation(operation_name)

        for i in range(machines):

            machine = Machine(
                self.env,
                i + 1,
                f"{operation_name} Machine {i+1}",
                operation_name,
                processing_time,
                machine_condition,
                recovery_mode
            )

            operation.add_machine(machine)

        self.operations.append(operation)

    # -------------------------------------------------

    def completed_components(self):

        return sum(
            machine.completed_components
            for operation in self.operations
            for machine in operation.machines
        )

    # -------------------------------------------------

    def total_processing_time(self):

        return sum(
            component.total_processing_time
            for component in self.components
        )

    # -------------------------------------------------

    def average_processing_time(self):

        if self.quantity == 0:
            return 0

        return round(
            self.total_processing_time() / self.quantity,
            2
        )

    # -------------------------------------------------

    def average_waiting_time(self):

        if self.quantity == 0:
            return 0

        total_wait = sum(
            component.total_waiting_time
            for component in self.components
        )

        return round(total_wait / self.quantity, 2)

    # -------------------------------------------------

    def total_energy(self):

        total = 0

        for operation in self.operations:

            for machine in operation.machines:

                total += machine.total_energy_consumed

        return round(total, 2)

    # -------------------------------------------------

    def throughput(self, simulation_time):

     if simulation_time == 0:
        return 0

     completed = self.completed_components()

     return round(
        completed / (simulation_time / 60),
        2
    )

    # -------------------------------------------------

    def average_utilization(self):

        values = []

        for operation in self.operations:

            for machine in operation.machines:

                values.append(machine.utilization())

        if len(values) == 0:
            return 0

        return round(sum(values) / len(values), 2)

    # -------------------------------------------------

    def average_availability(self):

        values = []

        for operation in self.operations:

            for machine in operation.machines:

                values.append(machine.availability())

        if len(values) == 0:
            return 0

        return round(sum(values) / len(values), 2)

    # -------------------------------------------------

    def oee(self):

        return round(
            (
                self.average_availability()
                *
                self.average_utilization()
            ) / 100,
            2
        )

    # -------------------------------------------------

    def summary(self):

        print("\n========== FACTORY ==========\n")

        print(f"Component : {self.component_name}")

        print(f"Quantity  : {self.quantity}")

        print("\nOperations\n")

        for operation in self.operations:

            print(operation.operation_name)

            for machine in operation.machines:

                print(f"   {machine.machine_name}")

        print("\n=============================\n")