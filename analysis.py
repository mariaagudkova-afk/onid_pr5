import random
import math
import statistics

class MM1_Simulation:
    """Имитационная модель M/M/1 с корректным учётом времени пребывания"""
    
    def __init__(self, lambda_rate, mu_rate, sim_time):
        self.lambda_rate = lambda_rate
        self.mu_rate = mu_rate
        self.sim_time = sim_time
        
    def _exp_rv(self, rate):
        """Генерация экспоненциально распределённой величины"""
        return -math.log(1.0 - random.random()) / rate
        
    def run(self):
        random.seed(42)
        
        current_time = 0.0
        next_arrival = self._exp_rv(self.lambda_rate)
        next_departure = float('inf')
        
        server_busy = False
        queue = []  # храним времена прихода заявок
        
        system_times = []  # полное время в системе
        waiting_times = [] # время ожидания в очереди
        
        # Статистика для L и rho
        last_event_time = 0.0
        busy_time = 0.0
        total_items_time = 0.0
        
        # Состояние текущего обслуживаемого клиента
        current_arrival = None
        service_start = None
        
        while current_time < self.sim_time:
            # Выбор следующего события
            if next_arrival < next_departure:
                current_time = next_arrival
                event_type = 'arrival'
            else:
                current_time = next_departure
                event_type = 'departure'
            
            # Сбор интегральной статистики
            dt = current_time - last_event_time
            if server_busy:
                busy_time += dt
            items = len(queue) + (1 if server_busy else 0)
            total_items_time += items * dt
            last_event_time = current_time
            
            if event_type == 'arrival':
                arrival_time = current_time
                if server_busy:
                    queue.append(arrival_time)
                else:
                    server_busy = True
                    service_time = self._exp_rv(self.mu_rate)
                    next_departure = current_time + service_time
                    current_arrival = arrival_time
                    service_start = current_time
                next_arrival = current_time + self._exp_rv(self.lambda_rate)
                
            elif event_type == 'departure':
                if server_busy and current_arrival is not None:
                    # Завершение обслуживания: считаем время для уходящего клиента
                    sys_time = current_time - current_arrival
                    wait_time = service_start - current_arrival
                    system_times.append(sys_time)
                    waiting_times.append(wait_time)
                    
                    if queue:
                        # Начинаем обслуживание следующего из очереди
                        current_arrival = queue.pop(0)
                        service_start = current_time
                        service_time = self._exp_rv(self.mu_rate)
                        next_departure = current_time + service_time
                    else:
                        server_busy = False
                        next_departure = float('inf')
                        current_arrival = None
                        service_start = None
        
        # Итоговые метрики
        rho_hat = busy_time / self.sim_time
        l_hat = total_items_time / self.sim_time
        w_hat = statistics.mean(system_times) if system_times else 0.0
        wq_hat = statistics.mean(waiting_times) if waiting_times else 0.0
        
        return {
            'rho_hat': rho_hat,
            'l_hat': l_hat,
            'w_hat': w_hat,
            'wq_hat': wq_hat,
            'served': len(system_times)
        }


if __name__ == '__main__':
    model = MM1_Simulation(lambda_rate=8.0, mu_rate=10.0, sim_time=10000.0)
    res = model.run()
    
    print(f"Обслужено заявок: {res['served']}")
    print(f"Загрузка системы (ρ): {res['rho_hat']:.4f}")
    print(f"Среднее число в системе (L): {res['l_hat']:.4f}")
    print(f"Среднее время в системе (W): {res['w_hat']:.4f} нед.")
    print(f"Среднее время ожидания (Wq): {res['wq_hat']:.4f} нед.")