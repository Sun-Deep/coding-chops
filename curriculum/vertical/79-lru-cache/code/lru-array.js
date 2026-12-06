// For the cost comparison only: the order kept in an array, so every use
// searches for the key and shifts everything after it.
class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.values = new Map();
    this.order = [];
  }
  get(key) {
    if (!this.values.has(key)) return -1;
    this.order.splice(this.order.indexOf(key), 1);
    this.order.push(key);
    return this.values.get(key);
  }
  put(key, value) {
    if (this.values.has(key)) this.order.splice(this.order.indexOf(key), 1);
    this.values.set(key, value);
    this.order.push(key);
    if (this.order.length > this.capacity) this.values.delete(this.order.shift());
  }
}
