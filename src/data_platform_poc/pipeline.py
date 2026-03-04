from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable


@dataclass(slots=True)
class DataJob:
    name: str
    deps: list[str] = field(default_factory=list)
    handler: Callable[[], dict] | None = None


@dataclass(slots=True)
class PipelineRunResult:
    plan: list[str]
    executed: list[str]
    failed: list[str]


class PipelineRunner:
    def __init__(self, jobs: Iterable[DataJob]):
        self._jobs = {job.name: job for job in jobs}
        if not self._jobs:
            raise ValueError('at least one job is required')

    def plan(self) -> list[str]:
        order: list[str] = []
        state: dict[str, int] = {name: 0 for name in self._jobs}

        def visit(name: str) -> None:
            if name not in self._jobs:
                raise ValueError(f'missing dependency: {name}')
            if state[name] == 1:
                raise ValueError('cycle detected in pipeline dependencies')
            if state[name] == 2:
                return

            state[name] = 1
            for dep in self._jobs[name].deps:
                visit(dep)
            state[name] = 2
            order.append(name)

        for name in self._jobs:
            visit(name)

        return order

    def run(self, dry_run: bool, max_retries: int = 1) -> PipelineRunResult:
        execution_plan = self.plan()
        if dry_run:
            return PipelineRunResult(plan=execution_plan, executed=[], failed=[])

        executed: list[str] = []
        failed: list[str] = []

        for job_name in execution_plan:
            job = self._jobs[job_name]
            if job.handler is None:
                executed.append(job_name)
                continue

            success = False
            attempts = 0
            while attempts <= max_retries:
                attempts += 1
                try:
                    job.handler()
                    success = True
                    break
                except Exception:
                    if attempts > max_retries:
                        failed.append(job_name)
                        break

            if success:
                executed.append(job_name)
            else:
                break

        return PipelineRunResult(plan=execution_plan, executed=executed, failed=failed)

    def to_markdown_report(self, result: PipelineRunResult) -> str:
        lines = [
            '# Spotify Data Platform POC Report',
            '',
            '## Planned Jobs',
        ]
        lines.extend(f'- {name}' for name in result.plan)
        lines.append('')
        lines.append('## Execution Summary')
        lines.append(f'- Executed: {len(result.executed)}')
        lines.append(f'- Failed: {len(result.failed)}')
        return '\n'.join(lines)
