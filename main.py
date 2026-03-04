from __future__ import annotations

from data_platform_poc.pipeline import DataJob, PipelineRunner


def main() -> None:
    jobs = [
        DataJob(name='extract'),
        DataJob(name='transform', deps=['extract']),
        DataJob(name='publish', deps=['transform']),
    ]
    runner = PipelineRunner(jobs)
    result = runner.run(dry_run=True)
    print(runner.to_markdown_report(result))


if __name__ == '__main__':
    main()
