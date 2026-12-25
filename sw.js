/* Topt Studio legacy service-worker cleanup.
   This replaces the previous third-party advertising/push worker.
   It removes its push subscription and unregisters itself. */
self.addEventListener("install", function (event) {
  event.waitUntil(self.skipWaiting());
});

self.addEventListener("activate", function (event) {
  event.waitUntil((async function () {
    try {
      if (self.registration.pushManager) {
        const subscription = await self.registration.pushManager.getSubscription();
        if (subscription) await subscription.unsubscribe();
      }
    } catch (error) {}

    try {
      await self.registration.unregister();
    } catch (error) {}
  }()));
});
