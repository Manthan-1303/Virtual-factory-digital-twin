class Component:
    """
    Represents a single product/component moving through the factory.
    """

    def __init__(self, component_id, component_name):

        self.component_id = component_id
        self.component_name = component_name

        self.status = "Waiting"

        self.current_operation = 0
        self.current_machine = None

        self.arrival_time = 0
        self.start_time = None
        self.completion_time = None

        self.total_waiting_time = 0
        self.total_processing_time = 0

        self.operation_history = []

    def start_operation(self, machine_name, current_time):

        self.status = "Processing"
        self.current_machine = machine_name
        self.start_time = current_time

    def finish_operation(self, processing_time, current_time):

        self.total_processing_time += processing_time
        self.current_operation += 1
        self.completion_time = current_time

        self.operation_history.append({
            "Machine": self.current_machine,
            "Start": self.start_time,
            "Finish": current_time,
            "Processing Time": processing_time
        })

        self.current_machine = None
        self.status = "Waiting"

    def complete(self):

        self.status = "Completed"

    def __str__(self):

        return f"{self.component_name}-{self.component_id}"