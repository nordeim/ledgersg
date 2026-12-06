import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { PrivacyCard } from "../components/privacy-card";

/**
 * P102/M-03 — the "Data & privacy" card (the Settings surface): the
 * subject-access export. The email input + the export button; the report
 * preview renders the subjects count + the JSON download affordance; a
 * no-subject (stranger) report renders the calm copy; the
 * can_export_data-less member sees the permission note instead.
 */

const reportFixture = {
  email: "billing@marina.example.sg",
  generated_at: "2026-12-06T02:00:00Z",
  count: 1,
  subjects: [
    {
      contact: { name: "Marina Consulting Group Pte Ltd", email: "billing@marina.example.sg" },
      consents: [{ channel: "EMAIL", is_live: true }],
      documents: [{ document_number: "INV-00001" }],
      payments: [],
    },
  ],
};

const subjectAccessMock = vi.fn();
// the permission gate's mutable state (P102): hasPermission consults it
let permissionGranted = true;

vi.mock("@/hooks/use-pdpa", () => ({
  useSubjectAccess: () => ({ mutateAsync: subjectAccessMock, isPending: false }),
}));

vi.mock("@/providers/auth-provider", () => ({
  useAuth: () => ({
    hasPermission: () => permissionGranted,
  }),
}));

vi.mock("@/hooks/use-toast", () => ({
  useToast: () => ({ toast: vi.fn() }),
  toast: vi.fn(),
}));

beforeEach(() => {
  vi.clearAllMocks();
  permissionGranted = true;
});

describe("PrivacyCard — the subject-access export", () => {
  it("exports the report and renders the subject count + the JSON download", async () => {
    const user = userEvent.setup();
    subjectAccessMock.mockResolvedValue(reportFixture);
    render(<PrivacyCard orgId="org-1" />);

    await user.type(screen.getByRole("textbox", { name: /individual's email/i }), "billing@marina.example.sg");
    await user.click(screen.getByRole("button", { name: /^export$/i }));

    await waitFor(() =>
      expect(subjectAccessMock).toHaveBeenCalledWith("billing@marina.example.sg")
    );
    await waitFor(() => expect(screen.getByText(/1 subject$/)).toBeInTheDocument());
    expect(
      screen.getByRole("button", { name: /download the subject-access json/i })
    ).toBeInTheDocument();
    expect(screen.getByText(/INV-00001/)).toBeInTheDocument();
  });

  it("the stranger's calm response renders the empty-subject report", async () => {
    const user = userEvent.setup();
    subjectAccessMock.mockResolvedValue({
      ...reportFixture,
      email: "stranger@example.com",
      count: 0,
      subjects: [],
    });
    render(<PrivacyCard orgId="org-1" />);

    await user.type(screen.getByRole("textbox", { name: /individual's email/i }), "stranger@example.com");
    await user.click(screen.getByRole("button", { name: /^export$/i }));

    // the calm contract: the SAME 200 shape with an empty subject set —
    // the count badge says 0, the preview carries the stranger's email
    await waitFor(() =>
      expect(screen.getByText(/0 subjects/)).toBeInTheDocument()
    );
    expect(screen.getByText(/stranger@example.com/)).toBeInTheDocument();
  });

  it("an export without an email surfaces the inline validation note", async () => {
    const user = userEvent.setup();
    render(<PrivacyCard orgId="org-1" />);

    await user.click(screen.getByRole("button", { name: /^export$/i }));
    expect(subjectAccessMock).not.toHaveBeenCalled();
    expect(
      screen.getByRole("alert")
    ).toHaveTextContent(/the export needs the individual's email/i);
  });
});

describe("PrivacyCard — the permission gate", () => {
  it("the can_export_data-less member sees the permission note, not the form", () => {
    permissionGranted = false;
    render(<PrivacyCard orgId="org-1" />);
    expect(
      screen.getByText(/role does not carry the data-export permission/i)
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("textbox", { name: /individual's email/i })
    ).not.toBeInTheDocument();
  });
});

/**
 * P103/M-07b — the integrity block: the export result shows the SHA-256
 * digest line (the tamper-evidence anchor the backend lands in the
 * append-only DATA_EXPORT audit row). The digest renders as an
 * aria-labelled line; a report without the block (the pre-P103 shape)
 * degrades gracefully.
 */
describe("PrivacyCard — the export's integrity digest", () => {
  it("renders the SHA-256 digest line when the report carries it", async () => {
    const user = userEvent.setup();
    subjectAccessMock.mockResolvedValue({
      ...reportFixture,
      integrity: {
        algorithm: "sha256",
        digest: "a3f5c9e21b7d40f8a3c6e5b1d9f2a8c7e4b6d1f3a9c2e5b7d1f4a8c3e6b9d2f5",
        payload: "subjects",
      },
    });
    render(<PrivacyCard orgId="org-1" />);

    await user.type(screen.getByRole("textbox", { name: /individual's email/i }), "billing@marina.example.sg");
    await user.click(screen.getByRole("button", { name: /^export$/i }));

    await waitFor(() =>
      expect(
        screen.getByLabelText(/the export's integrity digest/i)
      ).toBeInTheDocument()
    );
    expect(screen.getByLabelText(/the export's integrity digest/i)).toHaveTextContent(
      /sha-256 a3f5c9e21b7d40f8/i
    );
  });

  it("degrades gracefully when the integrity block is absent", async () => {
    const user = userEvent.setup();
    subjectAccessMock.mockResolvedValue(reportFixture); // no integrity block
    render(<PrivacyCard orgId="org-1" />);

    await user.type(screen.getByRole("textbox", { name: /individual's email/i }), "billing@marina.example.sg");
    await user.click(screen.getByRole("button", { name: /^export$/i }));

    await waitFor(() => expect(screen.getByText(/1 subject$/)).toBeInTheDocument());
    expect(screen.queryByLabelText(/the export's integrity digest/i)).not.toBeInTheDocument();
  });
});
