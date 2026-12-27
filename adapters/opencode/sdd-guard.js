// OpenCode execute.before -> check-execution.py guard. Only translates: the rules live in the verifier.
import { spawnSync } from "node:child_process"
import { fileURLToPath } from "node:url"

const checker = fileURLToPath(new URL("../skills/sdd-implement/scripts/check-execution.py", import.meta.url))

function operation(tool, input) {
  const path = input.path ?? input.filePath
  if (tool === "write") return { op: "write", path, content: input.content }
  if (tool === "edit")
    return { op: "edit", path, old: input.oldString, new: input.newString, all: input.replaceAll ?? false }
  if (tool === "patch" || tool === "apply_patch") return { op: "patch", patch: input.patchText }
}

export default {
  id: "sdd-guard",
  async setup(ctx) {
    if (process.env.SDD_GUARD === "off") return
    const root = ctx.location.directory
    await ctx.tool.hook("execute.before", (event) => {
      const op = operation(event.tool, event.input)
      if (!op) return
      const request = JSON.stringify({ root, cwd: root, config: [".opencode", "opencode.json", "opencode.jsonc"], operations: [op] })
      const result = spawnSync("python3", ["-B", checker, "guard"], { input: request, encoding: "utf8", timeout: 25000 })
      if (result.status !== 0)
        throw new Error(
          (result.stdout ?? "") + (result.stderr ?? "") ||
            `SDD guard não avaliou a edição (${result.error}); para desligar, a pessoa inicia o OpenCode com SDD_GUARD=off.`,
        )
    })
  },
}
