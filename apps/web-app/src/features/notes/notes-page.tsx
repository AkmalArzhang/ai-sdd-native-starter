import type { components } from "@api-contract";
import { useInfiniteQuery, useQueryClient } from "@tanstack/react-query";
import { FileText, Plus } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { type ApiClient, errorMessage, requiredData } from "@/lib/api/client";
import { NoteEditor } from "./note-editor";

export type Note = components["schemas"]["NoteView"];
const notesKey = ["notes"] as const;

export function NotesPage({ api }: { api: ApiClient }) {
  const [selection, setSelection] = useState<Note | "new" | null>(null);
  const queryClient = useQueryClient();
  const notes = useInfiniteQuery({
    queryKey: notesKey,
    initialPageParam: "",
    queryFn: async ({ pageParam, signal }) =>
      requiredData(
        (
          await api.GET("/api/v1/notes", {
            params: { query: { cursor: pageParam || undefined } },
            signal,
          })
        ).data,
      ),
    getNextPageParam: (page) => page.next_cursor ?? undefined,
  });
  const items = notes.data?.pages.flatMap((page) => page.items) ?? [];

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Notes</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Your private workspace notes.
          </p>
        </div>
        {selection === null && (
          <Button onClick={() => setSelection("new")}>
            <Plus size={16} /> New note
          </Button>
        )}
      </div>
      {selection !== null ? (
        <NoteEditor
          key={selection === "new" ? "new" : selection.id}
          api={api}
          note={selection === "new" ? undefined : selection}
          onClose={() => setSelection(null)}
          onChange={() =>
            void queryClient.invalidateQueries({ queryKey: notesKey })
          }
        />
      ) : (
        <>
          {notes.isPending && <p role="status">Loading notes…</p>}
          {notes.isError && (
            <div className="flex flex-wrap items-center gap-3">
              <p role="alert" className="text-sm text-destructive">
                {errorMessage(notes.error, "Could not load notes.")}
              </p>
              <Button variant="outline" onClick={() => void notes.refetch()}>
                Retry
              </Button>
            </div>
          )}
          {notes.isSuccess && items.length === 0 && (
            <div className="rounded-xl border border-dashed border-border bg-card p-8">
              <FileText size={24} className="text-primary" aria-hidden="true" />
              <h2 className="mt-4 text-lg font-semibold">No notes yet</h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Create a note to get started.
              </p>
            </div>
          )}
          {items.length > 0 && (
            <ul className="divide-y divide-border overflow-hidden rounded-xl border border-border bg-card">
              {items.map((note) => (
                <li key={note.id}>
                  <button
                    type="button"
                    className="w-full px-5 py-4 text-left hover:bg-accent"
                    onClick={() => setSelection(note)}
                  >
                    <span className="block truncate font-semibold">
                      {note.title}
                    </span>
                    {note.body && (
                      <span className="mt-1 block truncate text-sm text-muted-foreground">
                        {note.body}
                      </span>
                    )}
                    <time
                      dateTime={note.updated_at}
                      className="mt-2 block text-xs text-muted-foreground"
                    >
                      {new Date(note.updated_at).toLocaleDateString()}
                    </time>
                  </button>
                </li>
              ))}
            </ul>
          )}
          {notes.hasNextPage && (
            <Button
              variant="outline"
              disabled={notes.isFetchingNextPage}
              onClick={() => void notes.fetchNextPage()}
            >
              {notes.isFetchingNextPage ? "Loading…" : "Load more"}
            </Button>
          )}
        </>
      )}
    </section>
  );
}
