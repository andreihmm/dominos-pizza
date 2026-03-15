import queue
import threading
import time
import random
from math import sqrt
from timeit import default_timer as timer
import matplotlib.pyplot as plt

def eh_primo(x):
    """Função otimizada para verificar primalidade"""
    if x < 2:
        return False
    if x == 2:
        return True
    if x % 2 == 0:
        return False
    
    limit = int(sqrt(x)) + 1
    for i in range(3, limit, 2):
        if x % i == 0:
            return False
    return True

class Pizzaria:
    def __init__(self, num_pizzas=50):
        self.num_pizzas = num_pizzas
        self.pedidos_pendentes = queue.Queue()
        self.pizzas_prontas = queue.Queue()
        self.semaphore_forno = threading.Semaphore(3)  # Máximo 3 pizzas no forno
        self.todas_pizzas_feitas = threading.Event()  # Evento para sinalizar término
        self.lock_contador = threading.Lock()
        self.pizzas_processadas = 0
        self.pizzas_entregues = 0
        
        # Preencher fila de pedidos
        for i in range(num_pizzas):
            self.pedidos_pendentes.put(i)
    
    def chef(self, id_chef):
        """Thread do chef que prepara pizzas com números primos grandes"""
        while True:
            try:
                # Tenta pegar um pedido (não bloqueante)
                pedido_id = self.pedidos_pendentes.get(block=False)
            except queue.Empty:
                # Não há mais pedidos
                break
            
            # Gerar número grande e verificar primalidade
            num_grande = 10**13 + random.randint(0, 10**12)
            is_primo = eh_primo(num_grande)
            
            # Usar semáforo para limitar pizzas no forno
            with self.semaphore_forno:
                print(f"[Chef {id_chef}] Preparando pizza {pedido_id} com número {num_grande} "
                      f"(primo: {is_primo})")
                # Simular tempo de preparo
                time.sleep(random.uniform(0.1, 0.3))
                
                # Colocar pizza pronta na fila
                self.pizzas_prontas.put((pedido_id, num_grande, is_primo))
                
                # Atualizar contador
                with self.lock_contador:
                    self.pizzas_processadas += 1
                    if self.pizzas_processadas >= self.num_pizzas:
                        self.todas_pizzas_feitas.set()  # Sinalizar que todas as pizzas estão prontas
            
            self.pedidos_pendentes.task_done()
        
        print(f"[Chef {id_chef}] Finalizou todos os pedidos")
    
    def entregador(self, id_entregador):
        """Thread do entregador que entrega pizzas prontas"""
        while True:
            # Verificar se há pizzas para entregar ou se o trabalho acabou
            if (self.todas_pizzas_feitas.is_set() and 
                self.pizzas_prontas.empty()):
                break
            
            try:
                # Tentar pegar pizza com timeout
                pedido_id, num_grande, is_primo = self.pizzas_prontas.get(timeout=1.0)
                
                # Simular tempo de entrega
                time.sleep(random.uniform(0.2, 0.4))
                
                if is_primo:
                    print(f"[Entregador {id_entregador}] Entregue pizza premium {num_grande} "
                          f"(pedido {pedido_id})")
                else:
                    print(f"[Entregador {id_entregador}] Entregue pizza regular {num_grande} "
                          f"(pedido {pedido_id})")
                
                # Atualizar contador
                with self.lock_contador:
                    self.pizzas_entregues += 1
                
                self.pizzas_prontas.task_done()
                
            except queue.Empty:
                # Timeout ocorreu, verificar se devemos continuar
                if self.todas_pizzas_feitas.is_set():
                    continue
        
        print(f"[Entregador {id_entregador}] Finalizou entregas")

def executar_experimento(num_chefs, num_entregadores, num_pizzas=50):
    """Executa uma configuração específica e retorna o tempo total"""
    pizzaria = Pizzaria(num_pizzas)
    
    threads = []
    
    # Iniciar chefs
    for i in range(num_chefs):
        t = threading.Thread(target=pizzaria.chef, args=(i,))
        threads.append(t)
        t.start()
    
    # Iniciar entregadores
    for i in range(num_entregadores):
        t = threading.Thread(target=pizzaria.entregador, args=(i,))
        threads.append(t)
        t.start()
    
    # Aguardar conclusão
    start_time = timer()
    
    for thread in threads:
        thread.join()
    
    end_time = timer()
    
    # Aguardar término das filas
    pizzaria.pedidos_pendentes.join()
    pizzaria.pizzas_prontas.join()
    
    return end_time - start_time

def exibir_grafico(configuracoes, tempos):
    """Exibe gráfico de desempenho"""
    plt.figure(figsize=(10, 6))
    plt.plot(configuracoes, tempos, 'o-', linewidth=2, markersize=8)
    plt.xlabel('Número de Chefs + Entregadores')
    plt.ylabel('Tempo Total (s)')
    plt.title('Desempenho da Pizzaria Paralela')
    plt.grid(True, alpha=0.3)
    
    # Adicionar valores nos pontos
    for i, (config, tempo) in enumerate(zip(configuracoes, tempos)):
        plt.text(config, tempo, f'{tempo:.2f}s', 
                 ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.show()

def main():
    """Função principal com experimentos"""
    configuracoes = [1, 2, 4, 8]
    tempos = []
    
    print("=" * 60)
    print("EXPERIMENTO: PIZZARIA PARALELA")
    print("=" * 60)
    
    for n in configuracoes:
        print(f"\nConfiguração: {n} chefs + {n} entregadores")
        print("-" * 40)
        
        tempo = executar_experimento(n, n, num_pizzas=20)  # Reduzido para demonstração
        tempos.append(tempo)
        
        print(f"Tempo total: {tempo:.2f} segundos")
    
    print("\n" + "=" * 60)
    print("RESUMO DOS RESULTADOS")
    print("=" * 60)
    
    for n, tempo in zip(configuracoes, tempos):
        print(f"{n:2d} chefs + {n:2d} entregadores -> {tempo:6.2f} segundos")
    
    # Exibir gráfico
    exibir_grafico(configuracoes, tempos)

if __name__ == "__main__":
    main()