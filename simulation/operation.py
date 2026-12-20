class Operation:

    def __init__(self, operation_name):

        self.operation_name = operation_name

        self.machines = []

        self.components_completed = 0

        self.total_waiting_time = 0

    def add_machine(self, machine):

        self.machines.append(machine)

    def get_available_machine(self):

        return min(
            self.machines,
            key=lambda machine: len(machine.resource.queue)
        )

    def __str__(self):

        return self.operation_name