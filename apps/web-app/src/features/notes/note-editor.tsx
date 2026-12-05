import type { components } from "@api-contract";
import { useMutation } from "@tanstack/react-query";
import { Sparkles } from "lucide-react";
import { useId, useState } from "react";
import { Button } from "@/components/ui/button";
import { type ApiClient, errorMessage, requiredData } from "@/lib/api/client";

type NoteInput = components["schemas"]["NoteInput"];
type Note = components["schemas"]["NoteView"];

export function NoteEditor({
  api,
  note,
  onClose,
  onChange,
}: {
  api: ApiClient;
  note?: Note;
  onClose: () => void;
  onChange: () => void;
}) {
  const titleId = useId();
  const bodyId = useId();
  const [title, setTitle] = useState(note?.title ?? "");
  const [body, setBody] = useState(note?.body ?? "");
  const [confirmDelete, setConfirmDelete] = useState(false);
  const dirty = !note || title !== note.title || body !== note.body;
  const save = useMutation({
    mutationFn: async (data: NoteInput) =>
      requiredData(
        note
          ? (
              await api.PUT("/api/v1/notes/{note_id}", {
                params: { path: { note_id: note.id } },
                body: data,
              })
            ).data
          : (await api.POST("/api/v1/notes", { body: data })).data,
      ),
    onSuccess: () => {
      onChange();
      onClose();
    },
  });
  const remove = useMutation({
    mutationFn: async (id: string) => {
      await api.DELETE("/api/v1/notes/{note_id}", {
        params: { path: { note_id: id } },
      });
    },
    onSuccess: () => {
      onChange();
      onClose();
    },
  });
  const summary = useMutation({
    mutationFn: async (id: string) =>
      requiredData(
        (
          await api.POST("/api/v1/agents/notes/{note_id}/summary", {
            params: { path: { note_id: id } },
          })
        ).data,
      ),
  });
  const busy = save.isPending || remove.isPending || summary.isPending;
  const field =
    "w-full rounded-md border border-border bg-background px-3 py-2 text-sm";

  return (
    <div className="rounded-xl border border-border bg-card p-5 sm:p-6">
      <form
        className="space-y-4"
        onSubmit={(event) => {
          event.preventDefault();
          if (title.trim()) save.mutate({ title, body });
        }}
      >
        <h2 className="text-lg font-semibold">
          {note ? "Edit note" : "New note"}
        </h2>
        <div>
          <label htmlFor={titleId} className="mb-1.5 block text-sm font-medium">
            Title
          </label>
          <input
            className={field}
            id={titleId}
            maxLength={120}
            required
            value={title}
            onChange={(event) => setTitle(event.target.value)}
          />
        </div>
        <div>
          <label htmlFor={bodyId} className="mb-1.5 block text-sm font-medium">
            Note
          </label>
          <textarea
            className={field}
            id={bodyId}
            maxLength={12000}
            rows={7}
            value={body}
            onChange={(event) => setBody(event.target.value)}
          />
        </div>
        <div className="flex flex-wrap gap-2">
          <Button type="submit" disabled={busy || !dirty || !title.trim()}>
            {save.isPending ? "Saving…" : "Save note"}
          </Button>
          <Button variant="ghost" disabled={busy} onClick={onClose}>
            Back to notes
          </Button>
          {note && (
            <Button
              variant="outline"
              disabled={busy || dirty}
              onClick={() => summary.mutate(note.id)}
            >
              <Sparkles size={16} />{" "}
              {summary.isPending ? "Summarizing…" : "Summarize saved note"}
            </Button>
          )}
          {note && !confirmDelete && (
            <Button
              variant="ghost"
              disabled={busy}
              className="text-destructive"
              onClick={() => setConfirmDelete(true)}
            >
              Delete
            </Button>
          )}
        </div>
      </form>
      {note && confirmDelete && (
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <p className="mr-2 text-sm">Delete this note permanently?</p>
          <Button
            variant="outline"
            className="text-destructive"
            disabled={busy}
            onClick={() => remove.mutate(note.id)}
          >
            {remove.isPending ? "Deleting…" : "Delete note"}
          </Button>
          <Button
            variant="ghost"
            disabled={busy}
            onClick={() => setConfirmDelete(false)}
          >
            Cancel
          </Button>
        </div>
      )}
      {(save.error || remove.error || summary.error) && (
        <p role="alert" className="mt-4 text-sm text-destructive">
          {errorMessage(
            save.error ?? remove.error ?? summary.error,
            "The request failed. Try again.",
          )}
        </p>
      )}
      {summary.data && (
        <section
          aria-live="polite"
          className="mt-6 rounded-lg border border-border bg-muted p-4"
        >
          <h3 className="font-semibold">Summary</h3>
          <p className="mt-2 whitespace-pre-wrap break-words text-sm">
            {summary.data.output.summary}
          </p>
          {summary.data.output.themes.length > 0 && (
            <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-muted-foreground">
              {[...new Set(summary.data.output.themes)].map((theme) => (
                <li key={theme} className="break-words">
                  {theme}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
    </div>
  );
}
