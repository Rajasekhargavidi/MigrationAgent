// AI Generated Code by Deloitte + Cursor (BEGIN)
import { toscaBuffers } from './buffers.fixture';

/** Replace Tosca buffer tokens in strings (URLs, field values). */
export function resolveToscaString(input: string): string {
  let s = input;
  s = s.replace(/\{PL\[([^\]]+)\]\}/g, (_, k) => String(toscaBuffers.PL[k] ?? ''));
  s = s.replace(/\{B\[([^\]]+)\]\}/g, (_, k) => String(toscaBuffers.B[k] ?? ''));
  s = s.replace(/\{CP\[([^\]]+)\]\}/g, (_, k) => String(toscaBuffers.CP[k] ?? ''));
  return s;
}
// AI Generated Code by Deloitte + Cursor (END)
