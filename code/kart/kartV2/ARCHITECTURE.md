# Kart V2 Software Architecture

## Systeem Overzicht

Dit document beschrijft de software architectuur van de Kart V2 firmware. Het systeem is gebaseerd op ESP-IDF (FreeRTOS) en maakt gebruik van een taak-gebaseerde structuur (Task-based architecture) om real-time responsiviteit te garanderen.

### Data Flow Diagram

Het onderstaande diagram toont hoe data van de remote controller wordt verwerkt en naar de hardware wordt gestuurd.

```mermaid
graph LR
    %% Styles
    classDef input fill:#f9f,stroke:#333,stroke-width:2px;
    classDef task fill:#61dafb,stroke:#333,stroke-width:2px,color:black;
    classDef queue fill:#fca130,stroke:#333,stroke-width:2px,color:black;
    classDef hw fill:#98e6ad,stroke:#333,stroke-width:2px,color:black;

    %% Nodes
    subgraph External [Input]
        Controller[Remote Controller]:::input
        EspNow[ESP-NOW Protocol]:::input
    end

    subgraph Core1 [Core 1 - High Performance]
        CommTask(TaskCommunication):::task
        ThrTask(TaskThrottle):::task
    end

    subgraph Core0 [Core 0 - Drivers & Utilities]
        SteerTask(TaskSteering):::task
        LedTask(TaskLed):::task
    end

    subgraph IPC [Inter-Process Communication]
        S_Queue([steering_queue]):::queue
        T_Queue([throttle_queue]):::queue
        L_Queue([led_queue]):::queue
    end

    subgraph Hardware [Hardware Output]
        Servo[Servo Motor]:::hw
        MotorDriver[DRV8833 Driver]:::hw
        LEDs[WS2812 LED Strip]:::hw
    end

    %% Connections
    Controller -->|Wireless| EspNow
    EspNow -->|Callback| CommTask
    
    %% Communication Task Output
    CommTask -->|push| S_Queue
    CommTask -->|push| T_Queue
    CommTask -->|push| L_Queue

    %% Steering Flow
    S_Queue -->|pop| SteerTask
    SteerTask -->|LEDC PWM| Servo

    %% Throttle Flow
    T_Queue -->|pop| ThrTask
    ThrTask -->|check limits| ThrTask
    ThrTask -->|LEDC PWM| MotorDriver

    %% LED Flow
    L_Queue -->|pop| LedTask
    LedTask -->|RMT| LEDs
```

## Componenten Beschrijving

### 1. Communicatie Taak (`TaskCommunication`)
*   **Locatie:** `src/communication.cpp`
*   **Prioriteit:** Hoog
*   **Rol:** Ontvangt data packets via ESP-NOW, parseert de `CarCommand` structuur en stuurt de commando's door naar de juiste subsystemen via queues.
*   **Logic:** Bevat geen zware logica, puur distributie om latency laag te houden.

### 2. Stuur Taak (`TaskSteering`)
*   **Locatie:** `src/steering.cpp`
*   **Rol:** Leest doelposities (-12 tot +12 graden) uit de wachtrij en stuurt de PWM generatie aan.
*   **Techniek:** Gebruikt `driver/ledc` voor nauwkeurige 50Hz servo signalen.

### 3. Aandrijving Taak (`TaskThrottle`)
*   **Locatie:** `src/throttle.cpp`
*   **Rol:** Regelt de motorsnelheid en richting.
*   **Veiligheid:** Implementeert failsafes zoals 'Force Stop' en 'Slow Mode' voordat de hardware wordt aangestuurd.
*   **Techniek:** Gebruikt `driver/ledc` voor PWM motor sturing en GPIO voor richting.

### 4. LED Taak (`TaskLed`)
*   **Locatie:** `src/led.cpp`
*   **Rol:** Stuurt de status LEDs aan (o.a. kleur van de controller overnemen).
*   **Techniek:** Gebruikt de RMT (Remote Control) peripheral omdat addressable LEDs (WS2812) strikte timing vereisen die moeilijk te garanderen is met normale GPIO toggling.

## Gebruikte Technieken

| Techniek | Toepassing | Waarom? |
| :--- | :--- | :--- |
| **FreeRTOS Queues** | Tussen alle taken | Zorgt voor veilige data-overdracht zonder "race conditions" en laat taken slapen als er geen werk is (CPU besparing). |
| **Task Pinning** | `xTaskCreatePinnedToCore` | Verdeelt de werklast over de twee cores van de ESP32S3. Core 1 doet het zware realtime werk, Core 0 doet de periferie. |
| **ESP-NOW** | Wireless | Veel lagere latency dan Wi-Fi of Bluetooth, cruciaal voor directe besturing. |
| **RMT** | LED Strip | Hardware-gebaseerde signaalgeneratie zodat de CPU niet vastloopt in `delay()` loops tijdens het sturen van kleuren. |
