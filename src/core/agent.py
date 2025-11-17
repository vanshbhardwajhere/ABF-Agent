
import os
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

USE_LLM = os.getenv("USE_LLM", "false").lower() in ("1", "true", "yes")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

class Session:
    def __init__(self, session_id=None):
        self._store = {}
        self.session_id = session_id or "s-1"

    def set(self, key, value):
        self._store[key] = value

    def get(self, key, default=None):
        return self._store.get(key, default)

    def snapshot(self):
        return dict(self._store)


class Agent:
    def __init__(self, name=None, parallel=False):
        self.name = name or self.__class__.__name__
        self.parallel = parallel

    def run(self, session: Session):
        raise NotImplementedError("Agent.run must be implemented")


class Coordinator:
    """
    Executes agents in a pipeline.
    - Sequential agents
    - Parallel groups (parallel=True)
    - Records:
        • execution time
        • last agent output
        • failures
    """

    def __init__(self, agents):
        self.agents = agents
        self.logger = logging.getLogger("Coordinator")

    def run_pipeline(self, session: Session):
        session.set("pipeline_errors", [])
        stage = []

        for ag in self.agents:
            if not ag.parallel:
                # flush parallel stage first
                if stage:
                    self._run_parallel(stage, session)
                    stage = []

                self._run_single(ag, session)

            else:
                stage.append(ag)

        if stage:
            self._run_parallel(stage, session)

        return session

    # ----------------------------------------------------
    # Run single agent sequentially
    # ----------------------------------------------------
    def _run_single(self, agent, session):
        start = time.time()
        self.logger.info(f"Running agent: {agent.name}")

        try:
            result = agent.run(session)
            duration = round(time.time() - start, 3)

            session.set(f"{agent.name}_time", duration)
            session.set(f"{agent.name}_output", result)

            self.logger.info(f"Agent {agent.name} finished in {duration}s")

        except Exception as e:
            self.logger.exception(f"Agent {agent.name} failed: {e}")
            session.get("pipeline_errors").append({agent.name: str(e)})

    # ----------------------------------------------------
    # Run agents in parallel
    # ----------------------------------------------------
    def _run_parallel(self, agents, session):
        names = [a.name for a in agents]
        self.logger.info(f"Running {len(agents)} agents in parallel: {names}")

        start = time.time()

        with ThreadPoolExecutor(max_workers=len(agents)) as ex:
            futures = {ex.submit(a.run, session): a for a in agents}

            for fut in as_completed(futures):
                agent = futures[fut]
                try:
                    result = fut.result()
                    session.set(f"{agent.name}_output", result)
                except Exception as e:
                    self.logger.exception(f"Agent {agent.name} failed: {e}")
                    session.get("pipeline_errors").append({agent.name: str(e)})

        duration = round(time.time() - start, 3)
        session.set("parallel_stage_time", duration)
        self.logger.info(f"Parallel stage finished in {duration}s")