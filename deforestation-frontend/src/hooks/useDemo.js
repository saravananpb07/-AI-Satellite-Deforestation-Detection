import { useState, useCallback, useRef } from 'react';
import { DEMO_STEPS } from '../data/mockData';

export const useDemo = () => {
  const [isRunning, setIsRunning] = useState(false);
  const [currentStep, setCurrentStep] = useState(-1);
  const [completedSteps, setCompletedSteps] = useState([]);
  const [demoLog, setDemoLog] = useState([]);
  const [isDone, setIsDone] = useState(false);
  const timeoutRefs = useRef([]);

  const resetDemo = useCallback(() => {
    timeoutRefs.current.forEach(clearTimeout);
    timeoutRefs.current = [];
    setIsRunning(false);
    setCurrentStep(-1);
    setCompletedSteps([]);
    setDemoLog([]);
    setIsDone(false);
  }, []);

  const runDemo = useCallback(() => {
    resetDemo();
    setIsRunning(true);

    let cumulativeDelay = 500;

    DEMO_STEPS.forEach((step, index) => {
      // Start step
      const startTimeout = setTimeout(() => {
        setCurrentStep(index);
        setDemoLog((prev) => [
          ...prev,
          {
            id: `log-${index}-start`,
            stepId: step.id,
            type: step.type,
            message: step.description,
            timestamp: new Date().toISOString(),
            status: 'active',
          },
        ]);
      }, cumulativeDelay);

      timeoutRefs.current.push(startTimeout);
      cumulativeDelay += step.duration;

      // Complete step
      const completeTimeout = setTimeout(() => {
        setCompletedSteps((prev) => [...prev, index]);
        setDemoLog((prev) =>
          prev.map((log) =>
            log.id === `log-${index}-start` ? { ...log, status: 'completed' } : log
          )
        );

        if (index === DEMO_STEPS.length - 1) {
          setIsRunning(false);
          setCurrentStep(-1);
          setIsDone(true);
        }
      }, cumulativeDelay);

      timeoutRefs.current.push(completeTimeout);
      cumulativeDelay += 200;
    });
  }, [resetDemo]);

  const getStepStatus = useCallback(
    (index) => {
      if (completedSteps.includes(index)) return 'complete';
      if (currentStep === index) return 'active';
      return 'pending';
    },
    [currentStep, completedSteps]
  );

  const progressPercent =
    DEMO_STEPS.length > 0
      ? Math.round((completedSteps.length / DEMO_STEPS.length) * 100)
      : 0;

  return {
    isRunning,
    currentStep,
    completedSteps,
    demoLog,
    isDone,
    progressPercent,
    runDemo,
    resetDemo,
    getStepStatus,
    steps: DEMO_STEPS,
  };
};

export default useDemo;
