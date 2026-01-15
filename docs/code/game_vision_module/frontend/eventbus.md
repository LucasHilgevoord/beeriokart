# EventBus
To route incoming socket messages to the correct part of the frontend without creating tightly coupled dependencies between modules, we used the EventBus pattern.

The eventbus event registry is defined in the `services/eventbus/bus.ts` and looks like the following;
```ts
export const Events = {
    onGameSetupDataFetched: 'onGameSetupDataFetched',
    onGameSetupComplete: 'onGameSetupComplete',
    onGameDataUpdated: 'onGameDataUpdated',
    onGameStart: 'onGameStart',
    onGameCountdown: 'onGameCountdown',
    onPlayerFinished: 'onPlayerFinished',
    onAllPlayersFinished: 'onAllPlayersFinished',
    onResetUI: 'onResetUI'
} as const;

export type GameEvents = typeof Events[keyof typeof Events];
export const Bus = new EventBus<GameEvents>();
```

We used a library from and an article on how it worked from [Medium.com by Aleksei Golubev](https://medium.com/@aleksei_golubev/eventbus-typescript-implementation-56347be70a5f). This article explains the concept of the pattern really easily.

> EventBus provides communication through the mechanism of firing events with value emission. The scheme of the pattern consists of three components: Emitter (often called Publisher ), EventBus and Subscriber. It looks like follows:
>![eventbus_00](../../../assets/diagrams/eventbus_00.png)
>There might be several emitters, which fire events and emit values, and subscribers
with handlers for those events. In fact emitted values are data exchange messages
between application components and events are the channel of communication. The
EventBus instance has the role of a mediator which provides a method for firing
events and a list of handlers. The pattern scheme can be extended a bit to be more precise:
>![eventbus_00](../../../assets/diagrams/eventbus_01.png)

However, We changed it a bit to fit the project better. Instead of passing all events through one generic handler and then filtering manually, the bus now supports per-event listeners. This means each listener is responsible for a single event, which makes it easier to read subscriptions, without having to add all the logic in the eventbus itself. As well as having an Event object which holds all the strings, this way you don't make mistakes when typing a string.


## EventBus Logic
The eventbus adds an event like this:
```ts
addListener(event: T, handler: (payload: any) => void): ISubscription {
    const key = generateKey();
    if (!this.handlers.has(event)) this.handlers.set(event, new Map());
    this.handlers.get(event)!.set(key, handler);
    return new Subscription<T>(this, event, key);
}
```

And unsubscribing is handled like this:
```ts
unsubscribe() {
    this.eventBus.removeListener(this.event, this.key);
}
```

## Start en stop listening to an event
```ts
let event = Bus.addListener(Events.eventName, (payload: SomeObject) => {
    // Function which gets executed when the event fires.

    // You can immediately unsubscribe so that it only happens once
    event.unsubscribe();
});
```

If you don't want to immediately unsubscribe one an event is fired, then do create an object to store the event in.
```ts
// Top of file
private event?: any;

this.event = Bus.addListener(Events.eventName, (payload: SomeObject) => {
    // Function which gets executed when the event fires.
});

// Add the '?', to make sure that when there is no event that it won't crash.
this.event?.unsubscribe();
```

## Fire an event
```ts
Bus.fire(Events.eventName, payload);
```