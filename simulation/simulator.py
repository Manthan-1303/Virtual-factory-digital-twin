import simpy
import copy


class Simulator:

    def __init__(self, factory):

        self.factory = factory
        self.env = factory.env

        self.started = False
        self.finished = False
        self.history = []

    # -------------------------------------------------

    def load_environment(self):

        for operation in self.factory.operations:

            for machine in operation.machines:

                machine.env = self.env
                machine.resource = simpy.Resource(
                    self.env,
                    capacity=1
                )

    # -------------------------------------------------

    def component_process(self, component):

        for operation in self.factory.operations:

            machine = operation.get_available_machine()

            yield self.env.process(
                machine.process_component(component)
            )

        component.complete()

    # -------------------------------------------------

    def start(self):

        if self.started:
            return

        self.load_environment()

        for component in self.factory.components:

            self.env.process(
                self.component_process(component)
            )

        self.started = True

        # Save initial state
        self.capture_snapshot()

    # -------------------------------------------------

    def capture_snapshot(self):

        snapshot = {

            "time": round(self.env.now, 2),

            "machines": [],

            "kpi": {

                "throughput": self.factory.throughput(
                    self.env.now
                ),

                "energy": self.factory.total_energy(),

                "utilization": self.factory.average_utilization(),

                "availability": self.factory.average_availability(),

                "oee": self.factory.oee()

            }

        }

        for operation in self.factory.operations:

            for machine in operation.machines:

                snapshot["machines"].append({

                    "operation": operation.operation_name,

                    "machine_name": machine.machine_name,

                    "status": machine.status,

                    "component": (
                        str(machine.current_component)
                        if machine.current_component
                        else None
                    ),

                    "progress": machine.progress,

                    "remaining_time": machine.remaining_time,

                    "queue": machine.queue_length,

                    "temperature": machine.temperature,

                    "max_temperature": machine.max_temperature,

                    "energy": machine.total_energy_consumed,

                    "completed": machine.completed_components,

                    "breakdowns": machine.breakdowns,

                    "repair_time": machine.total_repair_time,

                    "utilization": machine.utilization(),

                    "availability": machine.availability()

                })

        self.history.append(copy.deepcopy(snapshot))

    # -------------------------------------------------

    def step(self):

        if self.finished:
            return False

        if not self.started:
            self.start()

        try:

            self.env.step()

            self.capture_snapshot()

            return True

        except simpy.core.EmptySchedule:

            self.finished = True

            return False

    # -------------------------------------------------

    def current_snapshot(self):

        if len(self.history) == 0:
            return None

        return self.history[-1]

    # -------------------------------------------------

    def current_time(self):

        return round(self.env.now, 2)

    # -------------------------------------------------

    def is_finished(self):

        return self.finished

    def run(self):

     self.start()

     while self.step():
        pass

    def get_history(self):

        return self.history