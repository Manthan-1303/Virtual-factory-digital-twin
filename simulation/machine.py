import random
import simpy


class Machine:

    def __init__(
        self,
        env,
        machine_id,
        machine_name,
        operation_name,
        processing_time,
        machine_condition,
        recovery_mode):

     self.env = env

     self.machine_id = machine_id
     self.machine_name = machine_name
     self.operation_name = operation_name

     self.processing_time = processing_time
     self.machine_condition = machine_condition
     self.recovery_mode = recovery_mode

     self.resource = simpy.Resource(env, capacity=1)

     # Machine State
     self.status = "Idle"

# Current Component
     self.current_component = None

# Queue Information
     self.queue_length = 0

# Waiting Components
     self.waiting_components = []

# Current Operation Time
     self.remaining_time = 0

# Progress (%)
     self.progress = 0

     self.current_component = None

     self.queue_length = 0

     self.busy_time = 0
     self.idle_time = 0

     self.completed_components = 0

     self.breakdowns = 0
     self.total_repair_time = 0

    # -------- Temperature --------
     self.temperature = self.get_temperature()
     self.max_temperature = self.temperature

    # -------- Power --------
     self.power_rating = self.get_power_rating()
     self.total_energy_consumed = 0

     self.event_log = []

    def get_temperature(self):

        temperature = {
            "New": random.randint(28, 35),
            "Good": random.randint(35, 45),
            "Average": random.randint(45, 60),
            "Poor": random.randint(60, 75)
        }

        return temperature[self.machine_condition]
    def get_power_rating(self):

     power = {

        "Turning": 5,

        "Milling": 7,

        "Drilling": 4,

        "Threading": 3,

        "Grinding": 6,

        "Heat Treatment": 12

    }

     return power.get(self.operation_name, 5)
    def increase_temperature(self):

     rise = {
        "New": 1,
        "Good": 2,
        "Average": 3,
        "Poor": 5
    }

     self.temperature = min(
        self.temperature + rise[self.machine_condition],
        85
    )

     self.max_temperature = max(
        self.max_temperature,
        self.temperature
    )
    def cool_down(self):

     self.temperature = max(
        28,
        self.temperature - 3
    )
    
    def calculate_energy(self):

     energy = self.power_rating * (self.processing_time / 60)

     self.total_energy_consumed += energy
    def breakdown_probability(self):

        probability = {
            "New": 0.02,
            "Good": 0.05,
            "Average": 0.10,
            "Poor": 0.20
        }

        return probability[self.machine_condition]

    def repair_time(self):

        repair = {
            "New": (1, 2),
            "Good": (2, 4),
            "Average": (4, 6),
            "Poor": (6, 10)
        }

        low, high = repair[self.machine_condition]

        return random.randint(low, high)

    def process_component(self, component):

        with self.resource.request() as request:
            self.queue_length += 1
            self.waiting_components.append(component)
            yield request

            self.queue_length -= 1

            if component in self.waiting_components:
             self.waiting_components.remove(component)

            self.status = "Running"

            self.current_component = component

            self.progress = 0

            self.remaining_time = self.processing_time
            self.increase_temperature()

            self.current_component = component

            component.start_operation(
                self.machine_name,
                self.env.now
            )

            self.event_log.append(
                f"{self.env.now}: {component} started on {self.machine_name}"
            )

            # -------------------------
            # Breakdown Check
            # -------------------------

            if random.random() < self.breakdown_probability():

                self.status = "🔴 Breakdown"

                self.breakdowns += 1

                repair = self.repair_time()

                self.total_repair_time += repair

                self.event_log.append(
                    f"{self.env.now}: {self.machine_name} BROKE DOWN"
                )
                self.status = "🔧 Repairing"
                yield self.env.timeout(repair)

                self.event_log.append(
                    f"{self.env.now}: {self.machine_name} repaired after {repair} min"
                )

                self.status = "🟢 Running"

            # -------------------------
            # Processing
            # -------------------------

            for i in range(self.processing_time):

             self.progress = ((i + 1) / self.processing_time) * 100

             self.remaining_time = self.processing_time - (i + 1)

             yield self.env.timeout(1)
            self.calculate_energy()

            self.cool_down()

            component.finish_operation(
                self.processing_time,
                self.env.now
            )

            self.completed_components += 1

            self.busy_time += self.processing_time

            self.event_log.append(
                f"{self.env.now}: {component} completed on {self.machine_name}"
            )

            self.current_component = None

            self.status = "✅ Completed"

            self.progress = 100

            self.remaining_time = 0

            self.current_component = None

    def utilization(self):

        if self.env.now == 0:
            return 0

        return round(
            (self.busy_time / self.env.now) * 100,
            2
        )

    def availability(self):

        if self.env.now == 0:
            return 100

        downtime = self.total_repair_time

        return round(
            ((self.env.now - downtime) / self.env.now) * 100,
            2
        )

    def __str__(self):

        return self.machine_name
    def average_energy_per_component(self):

     if self.completed_components == 0:
        return 0

     return round(
        self.total_energy_consumed /
        self.completed_components,
        2
    )
    def average_temperature(self):

     return round(self.temperature, 2)