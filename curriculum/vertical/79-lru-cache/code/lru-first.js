class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.map = new Map();
  }
  get(key) {
    if (!this.map.has(key)) return -1;
    return this.map.get(key);
  }
  put(key, value) {
    this.map.set(key, value);
    if (this.map.size > this.capacity) {
      const [oldest] = this.map.keys();
      this.map.delete(oldest);
    }
  }
}
