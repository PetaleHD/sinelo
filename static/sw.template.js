/* Service Worker für Offline-Betrieb. Wird von build.py mit Version und Dateiliste gefüllt.
   Strategie: beim Installieren alles vorladen, danach zuerst aus dem Cache, sonst aus dem Netz. */
'use strict';
var VERSION = 'sinelo-__VERSION__';
var DATEIEN = __URLS__;

self.addEventListener('install', function (event) {
  event.waitUntil(caches.open(VERSION).then(function (cache) { return cache.addAll(DATEIEN); })
    .then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (event) {
  event.waitUntil(caches.keys().then(function (namen) {
    return Promise.all(namen.filter(function (n) { return n.indexOf('sinelo-') === 0 && n !== VERSION; })
      .map(function (n) { return caches.delete(n); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (event) {
  var req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) { return; }
  event.respondWith(caches.match(req).then(function (treffer) {
    return treffer || fetch(req).catch(function () {
      return req.mode === 'navigate' ? caches.match('/de/') : Response.error();
    });
  }));
});
