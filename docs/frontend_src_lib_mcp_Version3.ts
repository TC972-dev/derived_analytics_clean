// Optional MUI-MCP helper. Falls back to clipboard if no MCP client is available.
export async function sendTalkTrack(text: string, context?: Record<string, any>) {
  // If you expose an MCP client globally, adapt this call accordingly.
  // @ts-ignore
  const mcp = (window as any).mcpClient || (window as any).mcp;
  try {
    if (mcp?.actions?.createNote) {
      await mcp.actions.createNote({ text, context: context ?? {} });
      return { ok: true, via: "mcp" as const };
    }
  } catch (e) {
    // ignore and fallback
  }
  try {
    await navigator.clipboard.writeText(text);
    return { ok: true, via: "clipboard" as const };
  } catch (e) {
    return { ok: false, via: "none" as const, error: String(e) };
  }
}