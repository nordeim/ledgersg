/**
 * P199 (the hooks-tier thin siblings wave) — use-toast: the tier's
 * thinnest hook (56.00% statements / 10.00% branches at the wave's
 * measure). The module is a self-contained store (the shadcn/ui toast
 * pattern): the reducer, the remove queue, the imperative toast() API,
 * and the useToast subscription. Every row is self-contained against
 * the module-level store — the timer rows assert COUNT DELTAS (never
 * absolutes; the fake clock carries earlier rows' queued removals), the
 * store rows find by the fresh minted id (never list length).
 */

import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { renderHook, act } from "@testing-library/react";
import type { ReactNode } from "react";
import { reducer, toast, useToast, type State } from "../use-toast";

const T = (id: string) =>
  ({ id, title: `t-${id}`, open: true }) as State["toasts"][number];

const passthrough = ({ children }: { children: ReactNode }) => <>{children}</>;

describe("use-toast (P199 thin-siblings wave)", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it("ADD_TOAST prepends and the TOAST_LIMIT slice keeps only the newest 5", () => {
    let state: State = { toasts: [] };
    for (let i = 1; i <= 6; i++) {
      state = reducer(state, { type: "ADD_TOAST", toast: T(`t${i}`) });
    }
    expect(state.toasts).toHaveLength(5);
    // newest first — t6 at the head, t1 sliced away at the tail
    expect(state.toasts.map((t) => t.id)).toEqual([
      "t6",
      "t5",
      "t4",
      "t3",
      "t2",
    ]);
  });

  it("UPDATE_TOAST merges only the matching id", () => {
    let state: State = { toasts: [T("a"), T("b")] };
    state = reducer(state, {
      type: "UPDATE_TOAST",
      toast: { id: "b", title: "updated" },
    });
    expect(state.toasts[1].title).toBe("updated");
    expect(state.toasts[0].title).toBe("t-a"); // untouched
  });

  it("DISMISS_TOAST with an id closes only that toast", () => {
    let state: State = { toasts: [T("a"), T("b")] };
    state = reducer(state, { type: "DISMISS_TOAST", toastId: "a" });
    expect(state.toasts[0].open).toBe(false);
    expect(state.toasts[1].open).toBe(true); // the sibling stays open
    // the paired removal drops it from the list entirely
    state = reducer(state, { type: "REMOVE_TOAST", toastId: "a" });
    expect(state.toasts.map((t) => t.id)).toEqual(["b"]);
  });

  it("DISMISS_TOAST without an id closes every toast (the dismiss-all arm)", () => {
    let state: State = { toasts: [T("a"), T("b")] };
    state = reducer(state, { type: "DISMISS_TOAST" });
    expect(state.toasts.every((t) => t.open === false)).toBe(true);
  });

  it("REMOVE_TOAST without an id clears the whole list", () => {
    let state: State = { toasts: [T("a"), T("b")] };
    state = reducer(state, { type: "REMOVE_TOAST" });
    expect(state.toasts).toEqual([]);
  });

  it("the remove queue fires after TOAST_REMOVE_DELAY and drains its timer", () => {
    const before = vi.getTimerCount();
    // DISMISS queues the removal (the addToRemoveQueue side effect)
    reducer({ toasts: [T("q")] }, { type: "DISMISS_TOAST", toastId: "q" });
    expect(vi.getTimerCount()).toBe(before + 1); // exactly one new timer

    act(() => {
      vi.advanceTimersByTime(5000);
    });
    // the timeout dispatched REMOVE_TOAST against the store — the
    // timer itself is spent
    expect(vi.getTimerCount()).toBe(before);
  });

  it("the duplicate-queue guard: a second dismiss never queues a second timer", () => {
    const state: State = { toasts: [T("g")] };
    const before = vi.getTimerCount();
    reducer(state, { type: "DISMISS_TOAST", toastId: "g" });
    expect(vi.getTimerCount()).toBe(before + 1);
    // the guard: toastTimeouts still holds the id — no second timer
    reducer(state, { type: "DISMISS_TOAST", toastId: "g" });
    expect(vi.getTimerCount()).toBe(before + 1);
  });

  it("toast() mints an open toast and returns id + dismiss + update", () => {
    const handle = toast({ title: "hello" });
    expect(handle.id).toBeTruthy();

    // the imperative update merges into the same id
    act(() => {
      handle.update({ id: handle.id, title: "changed" } as State["toasts"][number]);
    });

    // the imperative dismiss closes it
    act(() => {
      handle.dismiss();
    });
    const { result } = renderHook(() => useToast(), { wrapper: passthrough });
    // the dismissed toast is still in the list but closed (removal is
    // the queued 5000ms step, not the dismiss itself)
    const row = result.current.toasts.find((t) => t.id === handle.id);
    expect(row).toBeDefined();
    expect(row?.open).toBe(false);
    expect(row?.title).toBe("changed"); // the update landed on the same row
  });

  it("onOpenChange(false) routes to the dismiss path (the X-button wiring)", () => {
    const handle = toast({ title: "wired" });
    const { result } = renderHook(() => useToast(), { wrapper: passthrough });
    const row = result.current.toasts.find((t) => t.id === handle.id);
    expect(row?.open).toBe(true);

    act(() => {
      row?.onOpenChange?.(false);
    });
    expect(
      result.current.toasts.find((t) => t.id === handle.id)?.open
    ).toBe(false);
  });

  it("useToast subscribes to the store and tears down on unmount", () => {
    const { result, unmount } = renderHook(() => useToast(), {
      wrapper: passthrough,
    });

    act(() => {
      toast({ title: "live" });
    });
    expect(result.current.toasts.some((t) => t.title === "live")).toBe(true);

    // the unmount removes the listener — a later toast does not throw
    unmount();
    act(() => {
      toast({ title: "after-unmount" });
    });
  });

  it("the hook-level dismiss helper dispatches against the store", () => {
    const handle = toast({ title: "helper" });
    const { result } = renderHook(() => useToast(), { wrapper: passthrough });
    expect(result.current.toasts.some((t) => t.id === handle.id)).toBe(true);

    act(() => {
      result.current.dismiss(handle.id);
    });
    expect(
      result.current.toasts.find((t) => t.id === handle.id)?.open
    ).toBe(false);
  });
});
