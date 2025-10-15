// Library source: https://medium.com/@aleksei_golubev/eventbus-typescript-implementation-56347be70a5f
// Updated EventBus implementation with per-event subscriptions

export type EventBusOptions = { processCurrentEventOnSubscribe?: boolean };
export const defaultEventBusOptions: EventBusOptions = {
    processCurrentEventOnSubscribe: false,
};

export interface ISubscription {
    unsubscribe(): void;
}

export interface EventBusI<T extends string> {
    fire(event: T, payload?: any): void;
    addListener(event: T, handler: (payload: any) => void): ISubscription;
    removeListener(event: T, key: string): void;
}

export function generateKey(): string {
    return `key_${Date.now()}-${Math.random()}`;
}

export class Subscription<T extends string> implements ISubscription {
    private key: string;
    private eventBus: EventBusI<T>;
    private event: T;

    constructor(eventBus: EventBusI<T>, event: T, key: string) {
        this.eventBus = eventBus;
        this.key = key;
        this.event = event;
    }

    unsubscribe() {
        this.eventBus.removeListener(this.event, this.key);
    }
}

export class EventBus<T extends string> implements EventBusI<T> {
    private handlers: Map<T, Map<string, (payload: any) => void>> = new Map();
    private options: EventBusOptions;
    private isFiring: boolean = false;

    constructor(options: EventBusOptions = defaultEventBusOptions) {
        this.options = options;
    }

    fire(event: T, payload?: any): void {
        const handlersForEvent = this.handlers.get(event);
        if (!handlersForEvent) return;

        this.isFiring = true;
        [...handlersForEvent.values()].forEach((handler) => {
            try {
                handler(payload);
            } catch (error) {
                console.error(
                    `Error in event handler for event '${String(event)}':`,
                    error
                );
            }
        });
        this.isFiring = false;
    }

    addListener(event: T, handler: (payload: any) => void): ISubscription {
        const key = generateKey();

        if (!this.handlers.has(event)) {
            this.handlers.set(event, new Map());
        }

        const handlersForEvent = this.handlers.get(event)!;

        if (!this.isFiring || this.options.processCurrentEventOnSubscribe) {
            handlersForEvent.set(key, handler);
        } else {
            setTimeout(() => handlersForEvent.set(key, handler));
        }

        return new Subscription<T>(this, event, key);
    }

    removeListener(event: T, key: string): void {
        this.handlers.get(event)?.delete(key);
    }
}
