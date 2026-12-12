// Tiny mutex so that several requests failing at once trigger only one /refresh call.
export class Mutex {
  #locked = null

  isLocked() {
    return this.#locked !== null
  }

  async acquire() {
    while (this.#locked) await this.#locked.promise
    let resolve
    const promise = new Promise((r) => (resolve = r))
    this.#locked = { promise, resolve }
    return () => {
      const lock = this.#locked
      this.#locked = null
      lock.resolve()
    }
  }

  async waitForUnlock() {
    while (this.#locked) await this.#locked.promise
  }
}
