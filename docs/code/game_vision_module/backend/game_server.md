# Game Server

## Overview
For the Beerio Kart project, communication with the frontend is handled using Socket.IO. The `GameServer` class acts as the central logic layer for this communication. It also provides an optional debug stream: when enabled, calling the `pushFrame()` function exposes camera frames through a simple HTTP endpoint. This allows developers to view the live camera output during debugging.

`Note that this endpoint is only available in debug mode and should never be used in production, as the Raspberry Pi requires as much computational headroom as possible.`

## Methods

### **Public**

### **Private**