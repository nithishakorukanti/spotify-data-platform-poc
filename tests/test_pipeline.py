import pytest

from data_platform_poc.pipeline import DataJob, PipelineRunner


def test_topological_order_respects_dependencies():
    jobs = [
        DataJob(name='extract', deps=[]),
        DataJob(name='transform', deps=['extract']),
        DataJob(name='publish', deps=['transform']),
    ]
    runner = PipelineRunner(jobs)
    assert runner.plan() == ['extract', 'transform', 'publish']


def test_cycle_detection_raises_error():
    jobs = [
        DataJob(name='a', deps=['c']),
        DataJob(name='b', deps=['a']),
        DataJob(name='c', deps=['b']),
    ]
    with pytest.raises(ValueError, match='cycle'):
        PipelineRunner(jobs).plan()


def test_dry_run_does_not_execute_handlers():
    called = {'extract': 0}

    def extract_handler():
        called['extract'] += 1
        return {'rows': 10}

    runner = PipelineRunner([DataJob(name='extract', deps=[], handler=extract_handler)])
    result = runner.run(dry_run=True)

    assert result.executed == []
    assert result.failed == []
    assert result.plan == ['extract']
    assert called['extract'] == 0


def test_retry_then_success_records_execution():
    attempts = {'transform': 0}

    def flaky_handler():
        attempts['transform'] += 1
        if attempts['transform'] < 2:
            raise RuntimeError('temporary outage')
        return {'status': 'ok'}

    runner = PipelineRunner([DataJob(name='transform', deps=[], handler=flaky_handler)])
    result = runner.run(dry_run=False, max_retries=2)

    assert result.failed == []
    assert result.executed == ['transform']
    assert attempts['transform'] == 2


def test_markdown_report_contains_summary():
    runner = PipelineRunner([DataJob(name='extract', deps=[])])
    result = runner.run(dry_run=True)
    report = runner.to_markdown_report(result)

    assert '# Spotify Data Platform POC Report' in report
    assert 'Planned Jobs' in report
    assert '- extract' in report
