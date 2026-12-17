/**
 * Bundled `stm32-course` skill provider.
 * 安装后技能出现在会话中（source = bundled），无需手工拷贝到 ~/.dsh/skills。
 */
import { readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

const PROVIDER_NAME = 'stm32-course'
const SKILL_NAME = 'stm32-course'
const SKILL_BODY_URL = new URL('./skills/stm32-course/SKILL.md', import.meta.url)
const RESOURCE_BASE = { kind: 'directory', path: fileURLToPath(new URL('./skills/stm32-course/', import.meta.url)) }
const INVOCATION = { modelInvocable: true, userInvocable: true }
const DESCRIPTION = 'STM32F103C8T6 嵌入式系统技术与应用课程的个性化学习路径教练。学生说“开始学习 STM32/继续学单片机/第N级/考我/提交实训”时使用：先学情诊断，再按十级进阶逐级执行“知识目标→知识过关→实训→判分→解锁”，自动判分并记录学习档案。也用于教师查看班级学情、调整课程与板卡映射。'

const CANDIDATE = {
  name: SKILL_NAME, description: DESCRIPTION, invocation: INVOCATION,
  provider: PROVIDER_NAME, source: 'bundled', resourceBase: RESOURCE_BASE,
  rank: 600, locator: SKILL_BODY_URL,
}
const provider = {
  name: PROVIDER_NAME,
  list: () => Promise.resolve([CANDIDATE]),
  async get() {
    return {
      name: SKILL_NAME, description: DESCRIPTION, invocation: INVOCATION,
      provider: PROVIDER_NAME, source: 'bundled', resourceBase: RESOURCE_BASE,
      content: await readFile(SKILL_BODY_URL, 'utf8'),
    }
  },
}

export const name = 'stm32-course-bundle'
export const inject = ['skills']
export function apply(ctx) { ctx.skills.registerProvider(() => provider) }
