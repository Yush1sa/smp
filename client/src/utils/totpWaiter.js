let resolveWaiter = null;
let rejectWaiter = null;

export function waitForTotp() {
  window.dispatchEvent(new CustomEvent("totp-required"));
  return new Promise((resolve, reject) => {
    resolveWaiter = resolve;
    rejectWaiter = reject;
  });
}

export function confirmTotp() {
    resolveWaiter?.();
    resolveWaiter = null;
    rejectWaiter = null;
}

export function cancelTotp() {
    rejectWaiter?.(new Error("TOTP cancelled"));
    resolveWaiter = null;
    rejectWaiter = null;
}