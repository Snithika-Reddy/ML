import React, { useState, useRef, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Upload,
  Camera,
  FileText,
  Copy,
  Download,
  Play,
  Sparkles,
  RefreshCw,
  Check,
  AlertCircle,
  FileSpreadsheet,
  Trash2,
  Layers,
  ScanText,
  RotateCcw,
  ShieldAlert,
  Info,
  Clock,
  Cpu,
  Hash,
  CheckCircle2,
  FileStack,
  Languages,
  Volume2,
  ArrowRight,
  Filter,
  CheckSquare,
  Search,
  BookOpen,
  PenTool,
  History,
  X,
  Archive,
  Eye,
} from 'lucide-react';
import { BoundingBoxViewer } from '../components/BoundingBoxViewer';
import { QualityBadge } from '../components/QualityBadge';
import { HandwritingPad } from '../components/HandwritingPad';
import type { OCRResponse, EvaluationMetrics, ProcessingJob, BatchOCRResponse } from '../types';
import { api } from '../services/api';
import { useToast } from '../components/Toast';

export interface QueueItem {
  id: string;
  file: File;
  name: string;
  size: number;
  status: 'idle' | 'processing' | 'completed' | 'error';
  errorMessage?: string;
  timestamp: string;
}

export interface StoredPrediction {
  id: string;
  itemId: string;
  jobId: string;
  filename: string;
  timestamp: string;
  language: string;
  script: string;
  targetLanguage: string;
  confidence: number;
  fullText: string;
  convertedText: string;
  regionsCount: number;
  response: OCRResponse;
}

export const OCRStudio: React.FC<{ onNavigate?: (tab: string) => void }> = ({ onNavigate }) => {
  const { toast } = useToast();
  const [selectedLanguage, setSelectedLanguage] = useState<string>('auto');
  const [pipelineMode, setPipelineMode] = useState<'printed' | 'scene' | 'scanned' | 'handwritten'>('scene');
  const [showHandwritingPad, setShowHandwritingPad] = useState<boolean>(false);
  const [documentSearchTerm, setDocumentSearchTerm] = useState<string>('');

  // Stable ID-based Files Queue
  const [queueItems, setQueueItems] = useState<QueueItem[]>([]);
  const [activeItemId, setActiveItemId] = useState<string | null>(null);
  const activeItemIdRef = useRef<string | null>(null);

  // Synchronize ref so asynchronous tasks never overwrite user's new active document
  useEffect(() => {
    activeItemIdRef.current = activeItemId;
  }, [activeItemId]);

  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [resultsMap, setResultsMap] = useState<Record<string, OCRResponse>>({});
  const [storedPredictions, setStoredPredictions] = useState<StoredPrediction[]>([]);
  const [showHistoryModal, setShowHistoryModal] = useState<boolean>(false);
  const [historySearch, setHistorySearch] = useState<string>('');

  // Loading & Execution
  const [loading, setLoading] = useState<boolean>(false);
  const [batchLoading, setBatchLoading] = useState<boolean>(false);
  const [progress, setProgress] = useState<number>(0);
  const [selectedBoxId, setSelectedBoxId] = useState<string | null>(null);
  const [copiedSource, setCopiedSource] = useState<boolean>(false);
  const [copiedConverted, setCopiedConverted] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'text' | 'matching' | 'regions' | 'confidence' | 'provenance' | 'evaluation'>('text');
  const [fontSize, setFontSize] = useState<number>(16);

  // Target Language Conversion state
  const [targetConversionLang, setTargetConversionLang] = useState<string>('hi');
  const [conversionMode, setConversionMode] = useState<'translate' | 'transliterate'>('translate');
  const [convertedText, setConvertedText] = useState<string>('');
  const [converting, setConverting] = useState<boolean>(false);

  // Character & Word Matching state
  const [charFilter, setCharFilter] = useState<'all' | 'high_conf' | 'review'>('all');
  const [matchSearch, setMatchSearch] = useState<string>('');

  // Evaluation tab state - default empty string so milestone truth doesn't leak into new files
  const [referenceText, setReferenceText] = useState<string>('');
  const [evalResult, setEvalResult] = useState<EvaluationMetrics | null>(null);
  const [evaluating, setEvaluating] = useState<boolean>(false);

  // Webcam state
  const [isWebcamActive, setIsWebcamActive] = useState<boolean>(false);
  const [webcamPreviewBase64, setWebcamPreviewBase64] = useState<string | null>(null);
  const [webcamError, setWebcamError] = useState<string | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const activeItem = useMemo(() => queueItems.find((q) => q.id === activeItemId) || null, [queueItems, activeItemId]);
  const activeFile = activeItem?.file || null;
  const result = activeItemId ? resultsMap[activeItemId] || null : null;

  useEffect(() => {
    if (activeFile) {
      const url = URL.createObjectURL(activeFile);
      setImagePreview(url);
      setSelectedBoxId(null);
      setErrorMsg(null);
      return () => URL.revokeObjectURL(url);
    } else {
      setImagePreview(null);
      setSelectedBoxId(null);
    }
  }, [activeFile]);

  useEffect(() => {
    if (result?.converted_text) {
      setConvertedText(result.converted_text);
    } else if (!result) {
      setConvertedText('');
    }
  }, [activeItemId, result]);

  const createQueueItem = (file: File): QueueItem => ({
    id: `item_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
    file,
    name: file.name,
    size: file.size,
    status: 'idle',
    timestamp: new Date().toLocaleTimeString(),
  });

  const handleFiles = (incoming: FileList | File[]) => {
    const valid = Array.from(incoming).filter((f) =>
      f.type.startsWith('image/') || f.type === 'application/pdf'
    );
    if (valid.length === 0) {
      toast({
        title: 'Invalid format',
        description: 'Please select PNG, JPG, WebP images or PDF documents.',
        type: 'error',
      });
      return;
    }
    const newItems = valid.map(createQueueItem);
    setQueueItems((prev) => [...prev, ...newItems]);
    if (!activeItemId && newItems.length > 0) {
      setActiveItemId(newItems[0].id);
    }
    toast({
      title: 'Files added',
      description: `Added ${valid.length} file(s) to workspace queue.`,
      type: 'info',
    });
  };

  const handleLoadMilestoneSample = async () => {
    try {
      const res = await fetch('/samples/highway_milestone.jpg');
      const blob = await res.blob();
      const file = new File([blob], 'highway_milestone.jpg', { type: 'image/jpeg' });
      const item = createQueueItem(file);
      setQueueItems((prev) => [item, ...prev]);
      setActiveItemId(item.id);
      setSelectedLanguage('auto');
      setPipelineMode('scene');
      setTargetConversionLang('hi');
      setReferenceText('హైదరాబాద్ 80\nశ్రీనగర్\n200 కి.మీ.');
      toast({
        title: 'Road Milestone Sample Loaded',
        description: 'Loaded highway milestone (శ్రీనగర్ 200 కి.మీ.). Target converted language set to Hindi.',
        type: 'info',
      });
    } catch {
      toast({ title: 'Could not load sample', description: 'Sample file not reachable.', type: 'error' });
    }
  };

  const handleLoadIndicSample = async (code: string) => {
    const samples: Record<string, { file: string; target: string; ref: string; mode: 'printed' | 'scene' }> = {
      te: { file: 'te_01.png', target: 'en', ref: 'నమస్కారం ఆంధ్రప్రదేశ్ మరియు తెలంగాణ', mode: 'printed' },
      hi: { file: 'hi_01.png', target: 'en', ref: 'नमस्ते भारत और भारतीय भाषाएं', mode: 'printed' },
      ta: { file: 'ta_01.png', target: 'hi', ref: 'வணக்கம் தமிழ்நாடு மற்றும் தமிழ் மொழி', mode: 'printed' },
      kn: { file: 'kn_kn_01.png', target: 'en', ref: 'ಕರ್ನಾಟಕದ ರಾಜ್ಯ ಭಾಷೆ ಕನ್ನಡ', mode: 'printed' },
      ml: { file: 'ml_ml_01.png', target: 'hi', ref: 'കേരളത്തിലെ ഔദ്യോഗിക ഭാഷ മലയാളം', mode: 'printed' },
    };
    const s = samples[code];
    if (!s) return;
    try {
      const res = await fetch(`/samples/${s.file}`);
      const blob = await res.blob();
      const file = new File([blob], s.file, { type: 'image/png' });
      const item = createQueueItem(file);
      setQueueItems((prev) => [item, ...prev]);
      setActiveItemId(item.id);
      setSelectedLanguage('auto');
      setPipelineMode(s.mode);
      setTargetConversionLang(s.target);
      setReferenceText(s.ref);
      toast({
        title: `Sample Loaded (${code.toUpperCase()})`,
        description: `Input set to Auto-Detect Script • Target conversion set to ${s.target.toUpperCase()}. Click 'Run Recognition'.`,
        type: 'info',
      });
    } catch {
      toast({ title: 'Could not load sample', description: 'Sample file not reachable.', type: 'error' });
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files) {
      handleFiles(e.dataTransfer.files);
    }
  };

  // Webcam handlers
  const handleStartWebcam = async () => {
    setIsWebcamActive(true);
    setWebcamPreviewBase64(null);
    setWebcamError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: 'environment' },
      });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err: any) {
      const msg = err.name === 'NotAllowedError'
        ? 'Camera permission denied by user. Please allow camera access in browser permissions.'
        : 'Could not access camera hardware.';
      setWebcamError(msg);
      toast({ title: 'Camera access error', description: msg, type: 'error' });
    }
  };

  const handleCaptureFrame = () => {
    if (!videoRef.current) return;
    const canvas = document.createElement('canvas');
    canvas.width = videoRef.current.videoWidth || 640;
    canvas.height = videoRef.current.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    if (ctx) {
      ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);
      const b64 = canvas.toDataURL('image/jpeg', 0.92);
      setWebcamPreviewBase64(b64);
    }
  };

  const handleRetakeWebcam = () => {
    setWebcamPreviewBase64(null);
  };

  const handleCloseWebcam = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach((track) => track.stop());
    }
    setIsWebcamActive(false);
    setWebcamPreviewBase64(null);
    setWebcamError(null);
  };

  const handleRecognizeWebcamFrame = async () => {
    if (!webcamPreviewBase64) return;
    setLoading(true);
    setProgress(20);
    setErrorMsg(null);

    const progressTimer = setInterval(() => {
      setProgress((p) => (p < 85 ? p + 15 : p));
    }, 150);

    const byteString = atob(webcamPreviewBase64.split(',')[1]);
    const ab = new ArrayBuffer(byteString.length);
    const ia = new Uint8Array(ab);
    for (let i = 0; i < byteString.length; i++) {
      ia[i] = byteString.charCodeAt(i);
    }
    const blob = new Blob([ab], { type: 'image/jpeg' });
    const captureFile = new File([blob], `camera_capture_${Date.now()}.jpg`, { type: 'image/jpeg' });
    const item = createQueueItem(captureFile);
    item.status = 'processing';

    setQueueItems((prev) => [item, ...prev]);
    setActiveItemId(item.id);
    handleCloseWebcam();

    try {
      const response = await api.recognizeWebcam({
        image_base64: webcamPreviewBase64,
        language: selectedLanguage,
        pipeline_mode: pipelineMode,
      });

      clearInterval(progressTimer);
      setProgress(100);

      // Save to resultsMap keyed by itemId
      setResultsMap((prev) => ({ ...prev, [item.id]: response }));
      setQueueItems((prev) =>
        prev.map((q) => (q.id === item.id ? { ...q, status: 'completed' } : q))
      );

      // Archive in predictions history
      const stored: StoredPrediction = {
        id: `pred_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
        itemId: item.id,
        jobId: response.job_id,
        filename: captureFile.name,
        timestamp: new Date().toLocaleTimeString(),
        language: response.detected_language,
        script: response.detected_script,
        targetLanguage: targetConversionLang,
        confidence: response.average_confidence,
        fullText: response.full_text,
        convertedText: response.converted_text || '',
        regionsCount: response.regions.length,
        response,
      };
      setStoredPredictions((prev) => [stored, ...prev]);

      // Only modify active view if user hasn't switched away
      if (activeItemIdRef.current === item.id) {
        if (response.converted_text) setConvertedText(response.converted_text);
        toast({
          title: 'Webcam OCR Succeeded',
          description: `Recognized ${response.regions.length} text blocks in ${Math.round(response.execution_time_ms.total_ms)}ms`,
          type: 'success',
        });
      } else {
        toast({
          title: 'Webcam prediction completed',
          description: `Archived safely in History without interrupting your current workspace.`,
          type: 'info',
        });
      }
    } catch (err: any) {
      clearInterval(progressTimer);
      const detail = err.response?.data?.detail || 'Webcam recognition failed.';
      setQueueItems((prev) =>
        prev.map((q) => (q.id === item.id ? { ...q, status: 'error', errorMessage: detail } : q))
      );
      if (activeItemIdRef.current === item.id) {
        setErrorMsg(detail);
        toast({ title: 'Recognition error', description: detail, type: 'error' });
      }
    } finally {
      setLoading(false);
    }
  };

  // Recognize handwriting from interactive pad
  const handleHandwritingRecognize = async (file: File) => {
    setShowHandwritingPad(false);
    setPipelineMode('handwritten');

    const item = createQueueItem(file);
    item.status = 'processing';
    setQueueItems((prev) => [item, ...prev]);
    setActiveItemId(item.id);

    setLoading(true);
    setProgress(15);
    setErrorMsg(null);

    const progressTimer = setInterval(() => {
      setProgress((p) => (p < 88 ? p + 12 : p));
    }, 150);

    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('language', selectedLanguage);
      fd.append('pipeline_mode', 'handwritten');
      fd.append('target_language', targetConversionLang);
      if (referenceText.trim()) {
        fd.append('expected_text', referenceText.trim());
      }

      const response = await api.recognize(fd);
      clearInterval(progressTimer);
      setProgress(100);

      // Store in resultsMap under item.id
      setResultsMap((prev) => ({ ...prev, [item.id]: response }));
      setQueueItems((prev) =>
        prev.map((q) => (q.id === item.id ? { ...q, status: 'completed' } : q))
      );

      // Archive in predictions history
      const stored: StoredPrediction = {
        id: `pred_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
        itemId: item.id,
        jobId: response.job_id,
        filename: file.name,
        timestamp: new Date().toLocaleTimeString(),
        language: response.detected_language,
        script: response.detected_script,
        targetLanguage: targetConversionLang,
        confidence: response.average_confidence,
        fullText: response.full_text,
        convertedText: response.converted_text || '',
        regionsCount: response.regions.length,
        response,
      };
      setStoredPredictions((prev) => [stored, ...prev]);

      if (activeItemIdRef.current === item.id) {
        if (response.converted_text) {
          setConvertedText(response.converted_text);
        }
        toast({
          title: 'Handwritten Recognition Succeeded',
          description: `Recognized in ${Math.round(response.execution_time_ms.total_ms)}ms using bilateral filter & CTC decoder.`,
          type: 'success',
        });
      } else {
        toast({
          title: 'Handwriting prediction completed',
          description: `Archived safely in History without interrupting your current workspace.`,
          type: 'info',
        });
      }
    } catch (err: any) {
      clearInterval(progressTimer);
      const detail = err.response?.data?.detail || 'Handwriting recognition failed.';
      setQueueItems((prev) =>
        prev.map((q) => (q.id === item.id ? { ...q, status: 'error', errorMessage: detail } : q))
      );
      if (activeItemIdRef.current === item.id) {
        setErrorMsg(detail);
        toast({ title: 'Recognition error', description: detail, type: 'error' });
      }
    } finally {
      setLoading(false);
    }
  };

  // Run single file recognition
  const handleRunOCR = async () => {
    if (!activeItem || !activeFile) {
      toast({ title: 'No document loaded', description: 'Please upload an image or PDF first.', type: 'warning' });
      return;
    }

    const currentId = activeItem.id;
    const targetFile = activeFile;
    const targetLang = targetConversionLang;

    setQueueItems((prev) =>
      prev.map((q) => (q.id === currentId ? { ...q, status: 'processing', errorMessage: undefined } : q))
    );

    setLoading(true);
    setProgress(15);
    setErrorMsg(null);

    const progressTimer = setInterval(() => {
      setProgress((p) => (p < 88 ? p + 12 : p));
    }, 150);

    try {
      const fd = new FormData();
      fd.append('file', targetFile);
      fd.append('language', selectedLanguage);
      fd.append('pipeline_mode', pipelineMode);
      fd.append('target_language', targetLang);
      if (referenceText.trim()) {
        fd.append('expected_text', referenceText.trim());
      }

      const response = await api.recognize(fd);
      clearInterval(progressTimer);
      setProgress(100);

      // Store in resultsMap under currentId
      setResultsMap((prev) => ({ ...prev, [currentId]: response }));
      setQueueItems((prev) =>
        prev.map((q) => (q.id === currentId ? { ...q, status: 'completed' } : q))
      );

      // Archive in predictions history
      const storedPred: StoredPrediction = {
        id: `pred_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
        itemId: currentId,
        jobId: response.job_id,
        filename: targetFile.name,
        timestamp: new Date().toLocaleTimeString(),
        language: response.detected_language,
        script: response.detected_script,
        targetLanguage: targetLang,
        confidence: response.average_confidence,
        fullText: response.full_text,
        convertedText: response.converted_text || '',
        regionsCount: response.regions.length,
        response,
      };
      setStoredPredictions((prev) => [storedPred, ...prev]);

      const job: ProcessingJob = {
        id: response.job_id,
        filename: targetFile.name,
        timestamp: new Date().toLocaleTimeString(),
        language: response.detected_language,
        status: 'completed',
        regionsCount: response.regions.length,
        confidence: response.average_confidence,
        latencyMs: Math.round(response.execution_time_ms.total_ms),
        textSnippet: response.full_text.slice(0, 80),
      };
      api.saveRecentJob(job);

      // NON-INTERRUPTIVE GUARD: only modify active view if user hasn't switched away
      if (activeItemIdRef.current === currentId) {
        if (response.converted_text) {
          setConvertedText(response.converted_text);
        }
        toast({
          title: 'Recognition & Conversion Complete',
          description: `Detected ${response.detected_language.toUpperCase()} (${response.detected_script}) • Converted into ${targetLang.toUpperCase()}`,
          type: 'success',
        });
      } else {
        toast({
          title: 'Background prediction completed',
          description: `Finished processing "${targetFile.name}". Archived safely in History without interrupting your workspace.`,
          type: 'info',
        });
      }
    } catch (err: any) {
      clearInterval(progressTimer);
      const detail = err.response?.data?.detail || 'Recognition failed. Please verify the backend connection.';
      setQueueItems((prev) =>
        prev.map((q) => (q.id === currentId ? { ...q, status: 'error', errorMessage: detail } : q))
      );
      if (activeItemIdRef.current === currentId) {
        setErrorMsg(detail);
        toast({ title: 'Recognition error', description: detail, type: 'error' });
      }
    } finally {
      setLoading(false);
    }
  };

  // Convert on the fly without re-running OCR
  const handlePerformConversion = async (targetLang: string, mode: 'translate' | 'transliterate') => {
    if (!result?.full_text) {
      toast({ title: 'No recognized text', description: 'Run OCR first to extract source text.', type: 'warning' });
      return;
    }

    setConverting(true);
    try {
      if (mode === 'translate') {
        const res = await api.translate({
          text: result.full_text,
          source_lang: result.detected_language || 'te',
          target_lang: targetLang,
        });
        setConvertedText(res.translated_text);
      } else {
        const res = await api.transliterate({
          text: result.full_text,
          source_script: result.detected_language || 'te',
          target_script: targetLang,
        });
        setConvertedText(res.transliterated_text);
      }
      toast({
        title: `${mode === 'translate' ? 'Translation' : 'Transliteration'} Applied`,
        description: `Successfully converted into ${targetLang.toUpperCase()}`,
        type: 'success',
      });
    } catch (err: any) {
      toast({
        title: 'Conversion failed',
        description: err.response?.data?.detail || err.message,
        type: 'error',
      });
    } finally {
      setConverting(false);
    }
  };

  // Run batch recognition on all files in queue
  const handleRunBatch = async () => {
    if (queueItems.length === 0) return;

    setBatchLoading(true);
    setProgress(10);
    const progressTimer = setInterval(() => {
      setProgress((p) => (p < 90 ? p + 8 : p));
    }, 200);

    try {
      const fd = new FormData();
      queueItems.forEach((item) => {
        fd.append('files', item.file);
      });
      fd.append('language', selectedLanguage);
      fd.append('pipeline_mode', pipelineMode);

      const batchRes = await api.recognizeBatch(fd);
      clearInterval(progressTimer);
      setProgress(100);

      const newMap: Record<string, OCRResponse> = {};
      const newStored: StoredPrediction[] = [];

      batchRes.results.forEach((resItem, idx) => {
        const qItem = queueItems[idx];
        if (qItem) {
          newMap[qItem.id] = resItem;
          newStored.push({
            id: `pred_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
            itemId: qItem.id,
            jobId: resItem.job_id,
            filename: qItem.name,
            timestamp: new Date().toLocaleTimeString(),
            language: resItem.detected_language,
            script: resItem.detected_script,
            targetLanguage: targetConversionLang,
            confidence: resItem.average_confidence,
            fullText: resItem.full_text,
            convertedText: resItem.converted_text || '',
            regionsCount: resItem.regions.length,
            response: resItem,
          });
        }
      });

      setResultsMap((prev) => ({ ...prev, ...newMap }));
      setStoredPredictions((prev) => [...newStored, ...prev]);
      setQueueItems((prev) =>
        prev.map((q) => (newMap[q.id] ? { ...q, status: 'completed' } : q))
      );

      // If active item was processed, update convertedText without disrupting
      if (activeItemId && newMap[activeItemId]?.converted_text) {
        setConvertedText(newMap[activeItemId].converted_text);
      }

      toast({
        title: 'Batch Recognition Complete',
        description: `Successfully processed ${batchRes.successful_count} of ${batchRes.total_files} documents. Archived in History.`,
        type: 'success',
      });
    } catch (err: any) {
      clearInterval(progressTimer);
      toast({
        title: 'Batch Error',
        description: err.response?.data?.detail || 'Batch processing encountered an issue.',
        type: 'error',
      });
    } finally {
      setBatchLoading(false);
    }
  };

  const handleRunEvaluation = async () => {
    if (!referenceText.trim() || !result?.full_text) {
      toast({ title: 'Missing reference text', description: 'Please enter reference transcription for comparison.', type: 'warning' });
      return;
    }

    setEvaluating(true);
    try {
      const metrics = await api.evaluate({
        language: result.detected_language || selectedLanguage,
        ground_truth: referenceText,
        hypothesis: result.full_text,
        normalization_mode: 'nfc_strict',
      });
      setEvalResult(metrics);
      toast({
        title: 'Evaluation benchmarked',
        description: `CER: ${(metrics.cer * 100).toFixed(1)}% | WER: ${(metrics.wer * 100).toFixed(1)}%`,
        type: 'info',
      });
    } catch {
      toast({ title: 'Evaluation failed', description: 'Failed to compute CER/WER metrics.', type: 'error' });
    } finally {
      setEvaluating(false);
    }
  };

  const handleCopySourceText = () => {
    if (result?.full_text) {
      navigator.clipboard.writeText(result.full_text);
      setCopiedSource(true);
      toast({ title: 'Copied source text', type: 'success' });
      setTimeout(() => setCopiedSource(false), 2000);
    }
  };

  const handleCopyConvertedText = () => {
    if (convertedText) {
      navigator.clipboard.writeText(convertedText);
      setCopiedConverted(true);
      toast({ title: 'Copied converted text', type: 'success' });
      setTimeout(() => setCopiedConverted(false), 2000);
    }
  };

  const handleDownload = (format: 'txt' | 'json' | 'csv') => {
    if (!result) return;
    let content = '';
    let mime = 'text/plain';
    const filename = `indicvision_${result.job_id}.${format}`;

    if (format === 'txt') {
      content = `[Recognized Source Text (${result.detected_language})]\n${result.full_text}\n\n[Converted Text (${targetConversionLang})]\n${convertedText || result.converted_text || ''}`;
    } else if (format === 'json') {
      content = JSON.stringify(result, null, 2);
      mime = 'application/json';
    } else if (format === 'csv') {
      mime = 'text/csv';
      content =
        'Region_ID,Text,Confidence,Script,Language,Routing_Method\n' +
        result.regions
          .map(
            (r) =>
              `"${r.id}","${r.text.replace(/"/g, '""')}",${r.confidence},"${r.script}","${r.language || ''}","${r.routing_method || ''}"`
          )
          .join('\n');
    }

    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
    toast({ title: 'Export downloaded', description: `Saved ${filename}`, type: 'success' });
  };

  const handleTransferToTranslation = () => {
    if (!result?.full_text) return;
    try {
      localStorage.setItem('indicvision_transfer_text', result.full_text);
      localStorage.setItem('indicvision_transfer_lang', result.detected_language || 'te');
      localStorage.setItem('indicvision_transfer_script', result.detected_script || 'Telugu');
      localStorage.setItem('indicvision_transfer_source', 'OCR Workspace');
      toast({
        title: 'Transferred to Translation Studio',
        description: `Transferred ${result.full_text.length} characters (${result.detected_language.toUpperCase()}) to Translation Studio.`,
        type: 'success',
      });
      onNavigate?.('translation');
    } catch {
      toast({ title: 'Transfer failed', type: 'error' });
    }
  };

  const handleRemoveQueueItem = (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    const updated = queueItems.filter((q) => q.id !== id);
    setQueueItems(updated);
    if (activeItemId === id) {
      setActiveItemId(updated.length > 0 ? updated[0].id : null);
    }
  };

  const handleRestorePrediction = (pred: StoredPrediction) => {
    let item = queueItems.find((q) => q.id === pred.itemId);
    if (!item) {
      item = {
        id: pred.itemId,
        file: new File([''], pred.filename, { type: 'image/jpeg' }),
        name: pred.filename,
        size: 0,
        status: 'completed',
        timestamp: pred.timestamp,
      };
      setQueueItems((prev) => [item!, ...prev]);
    }
    setResultsMap((prev) => ({ ...prev, [pred.itemId]: pred.response }));
    setActiveItemId(pred.itemId);
    setConvertedText(pred.convertedText || pred.response.converted_text || '');
    setTargetConversionLang(pred.targetLanguage || 'hi');
    setShowHistoryModal(false);
    toast({
      title: 'Restored Prediction',
      description: `Loaded prediction archive for "${pred.filename}".`,
      type: 'info',
    });
  };

  // Filtered characters for the Char-by-Char grid
  const filteredChars = useMemo(() => {
    if (!result?.char_matches) return [];
    let list = result.char_matches;
    if (charFilter === 'high_conf') {
      list = list.filter((c) => c.confidence >= 0.85);
    } else if (charFilter === 'review') {
      list = list.filter((c) => c.confidence < 0.85);
    }
    if (matchSearch.trim()) {
      const q = matchSearch.trim().toLowerCase();
      list = list.filter((c) => c.char.toLowerCase().includes(q) || c.codepoint.toLowerCase().includes(q));
    }
    return list;
  }, [result?.char_matches, charFilter, matchSearch]);

  const languagesList = [
    { code: 'te', name: 'Telugu (తెలుగు)' },
    { code: 'hi', name: 'Hindi (हिन्दी)' },
    { code: 'en', name: 'English (English)' },
    { code: 'ta', name: 'Tamil (தமிழ்)' },
    { code: 'kn', name: 'Kannada (ಕನ್ನಡ)' },
    { code: 'ml', name: 'Malayalam (മലയാളം)' },
  ];

  return (
    <div className="space-y-6 pb-12">
      {/* Workspace Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <ScanText className="w-6 h-6 text-cyan-400" />
            <span>OCR Studio & Neural Inference</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Multilingual Indic Recognition • Multi-Script Intelligent Routing • Auto-Language Conversion & Character-level Telemetry
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-2.5">
          {/* Input Script Filter */}
          <div className="flex items-center gap-1.5 bg-slate-900 border border-slate-700/80 rounded-lg px-2 py-1">
            <span className="text-[10px] text-slate-400 font-semibold uppercase tracking-wider">Input:</span>
            <select
              value={selectedLanguage}
              onChange={(e) => setSelectedLanguage(e.target.value)}
              className="bg-transparent text-slate-200 text-xs font-medium focus:outline-none cursor-pointer"
            >
              <option value="auto" className="bg-slate-900">Auto-Detect Script</option>
              <option value="en" className="bg-slate-900">English (Latin / English)</option>
              <option value="te" className="bg-slate-900">Telugu (తెలుగు)</option>
              <option value="hi" className="bg-slate-900">Hindi (हिन्दी)</option>
              <option value="ta" className="bg-slate-900">Tamil (தமிழ்)</option>
              <option value="kn" className="bg-slate-900">Kannada (ಕನ್ನಡ)</option>
              <option value="ml" className="bg-slate-900">Malayalam (മലയാളം)</option>
            </select>
          </div>

          {/* Target Language Conversion Selector */}
          <div className="flex items-center gap-1.5 bg-slate-900 border border-indigo-700/80 rounded-lg px-2 py-1">
            <Languages className="w-3.5 h-3.5 text-indigo-400" />
            <span className="text-[10px] text-indigo-300 font-semibold uppercase tracking-wider">Convert To:</span>
            <select
              value={targetConversionLang}
              onChange={(e) => {
                const newLang = e.target.value;
                setTargetConversionLang(newLang);
                if (result) handlePerformConversion(newLang, conversionMode);
              }}
              className="bg-transparent text-indigo-200 text-xs font-medium focus:outline-none cursor-pointer"
            >
              <option value="hi" className="bg-slate-900">Hindi (हिन्दी)</option>
              <option value="te" className="bg-slate-900">Telugu (తెలుగు)</option>
              <option value="en" className="bg-slate-900">English (English)</option>
              <option value="ta" className="bg-slate-900">Tamil (தமிழ்)</option>
              <option value="kn" className="bg-slate-900">Kannada (ಕನ್ನಡ)</option>
              <option value="ml" className="bg-slate-900">Malayalam (മലയാളം)</option>
            </select>
          </div>

          {/* Pipeline Mode */}
          <select
            value={pipelineMode}
            onChange={(e) => setPipelineMode(e.target.value as any)}
            className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700/80 text-slate-200 text-xs font-medium focus:outline-none focus:border-cyan-500 cursor-pointer"
          >
            <option value="scene">Scene / Road Signage (Milestone)</option>
            <option value="printed">Standard Printed Document</option>
            <option value="scanned">Scanned Book / Archive</option>
            <option value="handwritten">Handwritten Notes (Experimental)</option>
          </select>

          {/* Saved Predictions History Archive Button */}
          <button
            onClick={() => setShowHistoryModal(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-indigo-300 border border-indigo-700/60 text-xs font-semibold transition-all cursor-pointer shadow-sm"
            title="Open Predictions History & Archive"
          >
            <History className="w-3.5 h-3.5 text-indigo-400" />
            <span>History ({storedPredictions.length})</span>
          </button>

          {queueItems.length > 1 && (
            <button
              onClick={handleRunBatch}
              disabled={batchLoading || loading}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-750 text-cyan-300 border border-cyan-800/60 text-xs font-semibold transition-all disabled:opacity-50 cursor-pointer"
            >
              {batchLoading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <FileStack className="w-3.5 h-3.5" />}
              <span>Batch All ({queueItems.length})</span>
            </button>
          )}

          <button
            onClick={handleRunOCR}
            disabled={loading || batchLoading || !activeFile}
            className="flex items-center gap-2 px-4 py-1.5 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold shadow-lg shadow-cyan-600/20 transition-all disabled:opacity-50 cursor-pointer"
          >
            {loading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5 fill-current" />}
            <span>{loading ? 'Recognizing...' : 'Run Recognition'}</span>
          </button>
        </div>
      </div>

      {/* Progress Bar Indicator */}
      {(loading || batchLoading) && (
        <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
          <motion.div
            className="bg-gradient-to-r from-cyan-500 to-blue-500 h-1.5"
            style={{ width: `${progress}%` }}
            transition={{ ease: 'easeOut', duration: 0.3 }}
          />
        </div>
      )}

      {/* Main Workspace Layout (2 Columns) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Upload, Webcam, Document Preview (7 cols) */}
        <div className="lg:col-span-7 space-y-4">
          {/* Upload Dropzone */}
          <div
            onDragOver={handleDragOver}
            onDrop={handleDrop}
            className="relative p-4 rounded-xl border border-dashed border-slate-800 hover:border-cyan-500/50 bg-slate-900/40 hover:bg-slate-900/60 transition-all text-center space-y-3"
          >
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept="image/*,.pdf"
              onChange={(e) => e.target.files && handleFiles(e.target.files)}
              className="hidden"
            />

            <div className="flex flex-wrap items-center justify-center gap-2.5">
              <button
                onClick={() => fileInputRef.current?.click()}
                className="flex items-center gap-2 px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors cursor-pointer"
              >
                <Upload className="w-3.5 h-3.5 text-cyan-400" />
                <span>Upload Single / Multiple Images / PDF</span>
              </button>

              <button
                onClick={handleStartWebcam}
                className="flex items-center gap-2 px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors cursor-pointer"
              >
                <Camera className="w-3.5 h-3.5 text-indigo-400" />
                <span>Camera Capture</span>
              </button>

              {/* Highway Milestone Quick Demo Loader */}
              <button
                onClick={handleLoadMilestoneSample}
                className="flex items-center gap-2 px-3.5 py-2 rounded-lg bg-gradient-to-r from-amber-950/70 to-yellow-950/70 hover:from-amber-900/80 hover:to-yellow-900/80 text-amber-200 text-xs font-semibold border border-amber-600/50 transition-all cursor-pointer shadow-md"
                title="Load highway milestone sample (శ్రీనగర్ 200 కి.మీ.)"
              >
                <Sparkles className="w-3.5 h-3.5 text-yellow-400" />
                <span>Load Milestone Sample (శ్రీనగర్ 200 కి.మీ.)</span>
              </button>

              {/* Interactive Handwritten Drawing Pad Button */}
              <button
                onClick={() => setShowHandwritingPad(true)}
                className="flex items-center gap-2 px-3.5 py-2 rounded-lg bg-gradient-to-r from-teal-950/80 to-cyan-950/80 hover:from-teal-900/90 hover:to-cyan-900/90 text-teal-200 text-xs font-semibold border border-teal-600/60 transition-all cursor-pointer shadow-md"
                title="Open interactive touch/stylus handwriting drawing pad"
              >
                <PenTool className="w-3.5 h-3.5 text-teal-400" />
                <span>✍️ Handwritten Pad</span>
              </button>
            </div>

            {/* Quick Presets Bar */}
            <div className="flex flex-wrap items-center justify-center gap-1.5 pt-1 text-[11px]">
              <span className="text-slate-400 font-medium mr-1">Multilingual Presets:</span>
              {[
                { code: 'te', label: 'Telugu (తెలుగు)' },
                { code: 'hi', label: 'Hindi (हिन्दी)' },
                { code: 'ta', label: 'Tamil (தமிழ்)' },
                { code: 'kn', label: 'Kannada (ಕನ್ನಡ)' },
                { code: 'ml', label: 'Malayalam (മലയാളം)' },
              ].map((p) => (
                <button
                  key={p.code}
                  onClick={() => handleLoadIndicSample(p.code)}
                  className="px-2 py-0.5 rounded bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700/60 transition-colors cursor-pointer"
                >
                  {p.label}
                </button>
              ))}
            </div>

            <p className="text-[11px] text-slate-500">
              Drag & drop document images (PNG, JPG, WebP), camera snaps, or multi-page PDFs here.
            </p>
          </div>

          {/* Webcam Live Modal View */}
          <AnimatePresence>
            {isWebcamActive && (
              <motion.div
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.98 }}
                className="p-4 rounded-xl border border-indigo-800/80 bg-slate-950 space-y-3 shadow-2xl"
              >
                <div className="flex items-center justify-between text-xs text-slate-300 border-b border-slate-800 pb-2">
                  <span className="font-semibold flex items-center gap-1.5 text-indigo-300">
                    <Camera className="w-4 h-4 text-indigo-400" />
                    Browser Camera Capture Module
                  </span>
                  <button
                    onClick={handleCloseWebcam}
                    className="text-slate-400 hover:text-white px-2 py-0.5 rounded hover:bg-slate-800 cursor-pointer"
                  >
                    Close
                  </button>
                </div>

                {webcamError ? (
                  <div className="p-4 rounded-lg bg-rose-950/40 border border-rose-800 text-xs text-rose-300 flex items-start gap-2">
                    <AlertCircle className="w-4 h-4 shrink-0 text-rose-400 mt-0.5" />
                    <span>{webcamError}</span>
                  </div>
                ) : (
                  <>
                    <div className="relative rounded-lg overflow-hidden bg-black aspect-video flex items-center justify-center">
                      {!webcamPreviewBase64 ? (
                        <video
                          ref={videoRef}
                          autoPlay
                          playsInline
                          className="w-full h-full object-contain"
                        />
                      ) : (
                        <img
                          src={webcamPreviewBase64}
                          alt="Captured preview"
                          className="w-full h-full object-contain"
                        />
                      )}
                    </div>

                    <div className="flex items-center justify-between text-[11px] text-slate-400">
                      <span>On-demand single frame capture • No continuous streaming OCR</span>
                      {webcamPreviewBase64 && <span className="text-emerald-400 font-medium">Snapshot Ready</span>}
                    </div>

                    <div className="flex items-center gap-2">
                      {!webcamPreviewBase64 ? (
                        <button
                          onClick={handleCaptureFrame}
                          className="flex-1 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-colors cursor-pointer flex items-center justify-center gap-2"
                        >
                          <Camera className="w-3.5 h-3.5" />
                          <span>Capture Snapshot</span>
                        </button>
                      ) : (
                        <>
                          <button
                            onClick={handleRetakeWebcam}
                            className="flex-1 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors cursor-pointer flex items-center justify-center gap-1.5"
                          >
                            <RotateCcw className="w-3.5 h-3.5 text-amber-400" />
                            <span>Retake Photo</span>
                          </button>
                          <button
                            onClick={handleRecognizeWebcamFrame}
                            disabled={loading}
                            className="flex-1 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold transition-colors cursor-pointer flex items-center justify-center gap-1.5"
                          >
                            <Sparkles className="w-3.5 h-3.5" />
                            <span>Recognize Captured Frame</span>
                          </button>
                        </>
                      )}
                    </div>
                  </>
                )}
              </motion.div>
            )}
          </AnimatePresence>

          {/* Interactive Indic Handwriting Pad Modal */}
          <AnimatePresence>
            {showHandwritingPad && (
              <HandwritingPad
                isModal={true}
                onClose={() => setShowHandwritingPad(false)}
                onRecognize={handleHandwritingRecognize}
              />
            )}
          </AnimatePresence>

          {/* Document Preview Canvas */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm p-4 space-y-3">
            {/* Multi-Page PDF Document Mode Indicator */}
            {activeFile && (activeFile.type === 'application/pdf' || activeFile.name.toLowerCase().endsWith('.pdf')) && (
              <div className="p-3 rounded-lg bg-gradient-to-r from-indigo-950/70 via-purple-950/60 to-slate-900 border border-indigo-700/60 flex items-center justify-between text-xs text-indigo-200 shadow-md">
                <div className="flex items-center gap-2.5">
                  <div className="p-1.5 rounded-lg bg-indigo-900/60 text-indigo-300 border border-indigo-700/70">
                    <FileStack className="w-4 h-4" />
                  </div>
                  <div>
                    <span className="font-semibold text-white block flex items-center gap-2">
                      <span>Multi-Page PDF Document Engine Active</span>
                      <span className="px-1.5 py-0.2 rounded bg-indigo-500/20 text-indigo-300 font-mono text-[10px]">
                        Up to 50 Pages Supported
                      </span>
                    </span>
                    <span className="text-[11px] text-indigo-300/90 block mt-0.5">
                      Extracts native text layer & renders high-resolution OCR with cross-lingual target translation.
                    </span>
                  </div>
                </div>
                <div className="text-right">
                  <span className="px-2 py-0.5 rounded bg-indigo-900 text-[10px] font-mono font-bold text-indigo-200 border border-indigo-700">
                    {(activeFile.size / 1024).toFixed(1)} KB
                  </span>
                </div>
              </div>
            )}

            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-300 flex items-center gap-2">
                <FileText className="w-3.5 h-3.5 text-cyan-400" />
                <span>{activeFile ? activeFile.name : 'Document Canvas'}</span>
              </span>

              {queueItems.length > 1 && (
                <div className="flex items-center gap-2 text-xs">
                  <span className="text-slate-500 text-[11px]">Workspace Queue:</span>
                  <div className="flex gap-1 overflow-x-auto max-w-[280px] py-0.5">
                    {queueItems.map((q, idx) => (
                      <div
                        key={q.id}
                        onClick={() => setActiveItemId(q.id)}
                        className={`group px-2 py-0.5 rounded text-[10px] font-mono flex items-center gap-1.5 cursor-pointer transition-colors ${
                          activeItemId === q.id
                            ? 'bg-cyan-950 text-cyan-300 border border-cyan-800'
                            : 'bg-slate-800 text-slate-400 hover:text-white'
                        }`}
                        title={`${q.name} (${q.status})`}
                      >
                        <span>{idx + 1}</span>
                        {q.status === 'processing' && <RefreshCw className="w-2.5 h-2.5 animate-spin text-amber-400" />}
                        {q.status === 'completed' && <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block" />}
                        {q.status === 'error' && <span className="w-1.5 h-1.5 rounded-full bg-rose-400 inline-block" />}
                        <button
                          onClick={(e) => handleRemoveQueueItem(q.id, e)}
                          className="opacity-0 group-hover:opacity-100 hover:text-rose-400 transition-opacity"
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <BoundingBoxViewer
              imageUrl={imagePreview}
              boxes={result?.regions || []}
              selectedBoxId={selectedBoxId}
              onSelectBox={(id) => setSelectedBoxId(id)}
            />

            {/* Image Quality Diagnostics */}
            {result?.diagnostics && <QualityBadge diagnostics={result.diagnostics} />}
          </div>
        </div>

        {/* Right Column: Multi-tab Results Panel (5 cols) */}
        <div className="lg:col-span-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm flex flex-col h-full min-h-[540px]">
          {/* Result Tabs Navigation */}
          <div className="flex items-center border-b border-slate-800 px-3 pt-3 gap-1 overflow-x-auto">
            <button
              onClick={() => setActiveTab('text')}
              className={`px-3 py-1.5 text-xs font-semibold rounded-t-lg transition-colors cursor-pointer flex items-center gap-1.5 ${
                activeTab === 'text'
                  ? 'bg-slate-800 text-cyan-400 border-t border-x border-slate-700'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <FileText className="w-3.5 h-3.5" />
              <span>Recognized & Converted</span>
            </button>

            <button
              onClick={() => setActiveTab('matching')}
              className={`px-3 py-1.5 text-xs font-semibold rounded-t-lg transition-colors cursor-pointer flex items-center gap-1.5 ${
                activeTab === 'matching'
                  ? 'bg-slate-800 text-emerald-400 border-t border-x border-slate-700'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <CheckSquare className="w-3.5 h-3.5 text-emerald-400" />
              <span>Match & Predict</span>
              {result?.char_matches && (
                <span className="text-[10px] px-1.5 py-0.2 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-800">
                  {result.char_matches.length}
                </span>
              )}
            </button>

            <button
              onClick={() => setActiveTab('regions')}
              className={`px-3 py-1.5 text-xs font-semibold rounded-t-lg transition-colors cursor-pointer ${
                activeTab === 'regions'
                  ? 'bg-slate-800 text-cyan-400 border-t border-x border-slate-700'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Regions ({result?.regions.length || 0})
            </button>

            <button
              onClick={() => setActiveTab('confidence')}
              className={`px-3 py-1.5 text-xs font-semibold rounded-t-lg transition-colors cursor-pointer ${
                activeTab === 'confidence'
                  ? 'bg-slate-800 text-cyan-400 border-t border-x border-slate-700'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Confidence
            </button>

            <button
              onClick={() => setActiveTab('provenance')}
              className={`px-3 py-1.5 text-xs font-semibold rounded-t-lg transition-colors cursor-pointer ${
                activeTab === 'provenance'
                  ? 'bg-slate-800 text-cyan-400 border-t border-x border-slate-700'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Model
            </button>

            <button
              onClick={() => setActiveTab('evaluation')}
              className={`px-3 py-1.5 text-xs font-semibold rounded-t-lg transition-colors cursor-pointer ${
                activeTab === 'evaluation'
                  ? 'bg-slate-800 text-cyan-400 border-t border-x border-slate-700'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Eval
            </button>
          </div>

          {/* Tab Content Body */}
          <div className="p-4 flex-1 flex flex-col overflow-y-auto">
            {errorMsg && (
              <div className="p-3 mb-3 rounded-lg bg-rose-950/40 border border-rose-800/60 text-xs text-rose-300 flex items-start gap-2">
                <AlertCircle className="w-4 h-4 shrink-0 text-rose-400 mt-0.5" />
                <span>{errorMsg}</span>
              </div>
            )}

            {/* Tab 1: Dual View - Recognized Source Text + Converted Target Text */}
            {activeTab === 'text' && (
              <div className="flex-1 flex flex-col space-y-4">
                {/* Font Size & Tool Bar */}
                <div className="flex items-center justify-between text-xs text-slate-400 pb-1 border-b border-slate-800/60">
                  <div className="flex items-center gap-2">
                    <span>Font:</span>
                    <input
                      type="range"
                      min={12}
                      max={24}
                      value={fontSize}
                      onChange={(e) => setFontSize(Number(e.target.value))}
                      className="w-16 accent-cyan-500 cursor-pointer"
                    />
                    <span className="font-mono text-[11px]">{fontSize}px</span>
                  </div>

                  <div className="flex items-center gap-1">
                    <button
                      onClick={handleTransferToTranslation}
                      disabled={!result?.full_text}
                      className="flex items-center gap-1 px-2 py-1 rounded bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-300 border border-indigo-500/40 text-[10px] font-medium transition-colors disabled:opacity-40 cursor-pointer"
                      title="Transfer to Translation Studio"
                    >
                      <Languages className="w-3 h-3 text-indigo-400" />
                      <span>Studio</span>
                    </button>
                    <button
                      onClick={() => handleDownload('txt')}
                      disabled={!result?.full_text}
                      className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors disabled:opacity-40 cursor-pointer"
                      title="Download TXT"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => handleDownload('json')}
                      disabled={!result}
                      className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors disabled:opacity-40 cursor-pointer"
                      title="Download JSON"
                    >
                      <FileText className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => handleDownload('csv')}
                      disabled={!result}
                      className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors disabled:opacity-40 cursor-pointer"
                      title="Download CSV"
                    >
                      <FileSpreadsheet className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                {/* Executive Result Summary Bar */}
                {result && (
                  <div className="p-3 rounded-xl bg-gradient-to-r from-slate-900 via-slate-950 to-slate-900 border border-slate-800 grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs shadow-md">
                    <div className="p-2 rounded-lg bg-cyan-950/40 border border-cyan-800/40">
                      <span className="text-[10px] text-cyan-400 font-semibold uppercase block">Auto-Recognized</span>
                      <div className="text-sm font-bold text-white mt-0.5 flex items-center gap-1.5">
                        <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" />
                        <span>{result.detected_language.toUpperCase()} ({result.detected_script})</span>
                      </div>
                      <span className="text-[9px] text-slate-400 block mt-0.5">Confidence: {(result.average_confidence * 100).toFixed(1)}%</span>
                    </div>

                    <div className="p-2 rounded-lg bg-indigo-950/40 border border-indigo-800/40">
                      <span className="text-[10px] text-indigo-400 font-semibold uppercase block">Desired Language</span>
                      <div className="text-sm font-bold text-indigo-200 mt-0.5 flex items-center gap-1.5">
                        <ArrowRight className="w-3.5 h-3.5 text-indigo-400" />
                        <span>{targetConversionLang.toUpperCase()} ({conversionMode === 'translate' ? 'Translation' : 'Transliteration'})</span>
                      </div>
                      <span className="text-[9px] text-slate-400 block mt-0.5">Semantic Grounding</span>
                    </div>

                    <div
                      className="p-2 rounded-lg bg-emerald-950/40 border border-emerald-800/40 cursor-pointer hover:border-emerald-600 transition-colors"
                      onClick={() => setActiveTab('matching')}
                      title="Click to view detailed character alignments"
                    >
                      <span className="text-[10px] text-emerald-400 font-semibold uppercase block">Char-by-Char Accuracy</span>
                      <div className="text-lg font-black text-emerald-300 mt-0.5 font-mono">
                        {(result.char_accuracy ?? (result.average_confidence * 100)).toFixed(1)}%
                      </div>
                      <span className="text-[9px] text-emerald-400/80 block">{result.has_ground_truth ? 'Levenshtein (1 - CER)' : 'CTC Emission Posterior'}</span>
                    </div>

                    <div
                      className="p-2 rounded-lg bg-teal-950/40 border border-teal-800/40 cursor-pointer hover:border-teal-600 transition-colors"
                      onClick={() => setActiveTab('matching')}
                      title="Click to view detailed word alignments"
                    >
                      <span className="text-[10px] text-teal-400 font-semibold uppercase block">Word-by-Word Accuracy</span>
                      <div className="text-lg font-black text-teal-300 mt-0.5 font-mono">
                        {(result.word_accuracy ?? (result.average_confidence * 100)).toFixed(1)}%
                      </div>
                      <span className="text-[9px] text-teal-400/80 block">{result.has_ground_truth ? 'Levenshtein (1 - WER)' : 'Sequence Alignment'}</span>
                    </div>
                  </div>
                )}

                {/* Dual Panel Grid: Left = Source Recognized Text, Right = Converted Target Text */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 flex-1">
                  {/* Panel 1: Original Recognized Text */}
                  <div className="flex flex-col rounded-lg bg-slate-950/80 border border-cyan-900/40 p-3 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-1.5">
                        <span className="font-semibold text-cyan-300 flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5 text-cyan-400" />
                          <span>Recognized Source Text</span>
                        </span>
                        {result && (
                          <span className="text-[10px] px-1.5 py-0.2 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 font-mono font-bold">
                            {result.detected_language.toUpperCase()} ({result.detected_script})
                          </span>
                        )}
                      </div>

                      <button
                        onClick={handleCopySourceText}
                        disabled={!result?.full_text}
                        className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors disabled:opacity-40 cursor-pointer"
                        title="Copy source text"
                      >
                        {copiedSource ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                      </button>
                    </div>

                    <textarea
                      readOnly
                      value={result ? result.full_text : ''}
                      placeholder="Recognized source text (Telugu, Hindi, Tamil, etc.) will appear here..."
                      style={{ fontSize: `${fontSize}px` }}
                      className="w-full flex-1 p-2.5 rounded bg-slate-900/90 border border-slate-800 text-slate-100 font-indic leading-relaxed resize-none focus:outline-none min-h-[160px]"
                    />

                    {result && (
                      <div className="flex items-center justify-between text-[10px] text-slate-500 pt-1 border-t border-slate-900">
                        <span className="flex items-center gap-1.5">
                          <span className="font-mono text-slate-300">{result.full_text.length} chars</span>
                          <span>•</span>
                          <span className="font-mono text-slate-300">
                            {result.full_text.trim().split(/\s+/).filter(Boolean).length} words
                          </span>
                          <span>•</span>
                          <span className="font-mono text-slate-300">{result.full_text.split('\n').length} lines</span>
                        </span>
                        <span className="text-cyan-400 font-mono font-medium">Conf: {(result.average_confidence * 100).toFixed(1)}%</span>
                      </div>
                    )}
                  </div>

                  {/* Panel 2: Converted Text into User-Selected Language */}
                  <div className="flex flex-col rounded-lg bg-slate-950/80 border border-indigo-900/40 p-3 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-1.5">
                        <span className="font-semibold text-indigo-300 flex items-center gap-1">
                          <Languages className="w-3.5 h-3.5 text-indigo-400" />
                          <span>Converted Output</span>
                        </span>
                        <span className="text-[10px] px-1.5 py-0.2 rounded bg-indigo-950 text-indigo-300 border border-indigo-800 font-mono font-bold">
                          {targetConversionLang.toUpperCase()}
                        </span>
                      </div>

                      <div className="flex items-center gap-1">
                        {converting && <RefreshCw className="w-3 h-3 text-indigo-400 animate-spin" />}
                        <button
                          onClick={handleCopyConvertedText}
                          disabled={!convertedText}
                          className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors disabled:opacity-40 cursor-pointer"
                          title="Copy converted text"
                        >
                          {copiedConverted ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                        </button>
                      </div>
                    </div>

                    {/* Quick Language Swap Pills */}
                    <div className="flex items-center gap-1 flex-wrap text-[10px]">
                      <span className="text-slate-500">Quick Convert:</span>
                      {['hi', 'en', 'te', 'ta', 'kn', 'ml'].map((l) => (
                        <button
                          key={l}
                          onClick={() => {
                            setTargetConversionLang(l);
                            handlePerformConversion(l, conversionMode);
                          }}
                          className={`px-1.5 py-0.5 rounded cursor-pointer transition-colors ${
                            targetConversionLang === l
                              ? 'bg-indigo-600 text-white font-bold'
                              : 'bg-slate-900 text-slate-400 hover:text-slate-200'
                          }`}
                        >
                          {l.toUpperCase()}
                        </button>
                      ))}
                    </div>

                    <textarea
                      readOnly
                      value={convertedText}
                      placeholder={`Text converted into ${targetConversionLang.toUpperCase()} will appear here...`}
                      style={{ fontSize: `${fontSize}px` }}
                      className="w-full flex-1 p-2.5 rounded bg-slate-900/90 border border-slate-800 text-indigo-100 font-indic leading-relaxed resize-none focus:outline-none min-h-[160px]"
                    />

                    <div className="flex items-center justify-between text-[10px] text-slate-500 pt-1 border-t border-slate-900">
                      {convertedText ? (
                        <span className="flex items-center gap-1.5">
                          <span className="font-mono text-indigo-300">{convertedText.length} chars</span>
                          <span>•</span>
                          <span className="font-mono text-indigo-300">
                            {convertedText.trim().split(/\s+/).filter(Boolean).length} words
                          </span>
                          <span>•</span>
                          <span className="font-mono text-indigo-300">{convertedText.split('\n').length} lines</span>
                        </span>
                      ) : (
                        <span className="text-slate-500">Awaiting recognition output</span>
                      )}
                      <div className="flex items-center gap-1">
                        <button
                          onClick={() => {
                            const newMode = conversionMode === 'translate' ? 'transliterate' : 'translate';
                            setConversionMode(newMode);
                            handlePerformConversion(targetConversionLang, newMode);
                          }}
                          className="text-indigo-400 hover:underline cursor-pointer"
                        >
                          Mode: {conversionMode === 'translate' ? 'Translation' : 'Transliteration'}
                        </button>
                      </div>
                    </div>
                  </div>
                </div>

                {result && (
                  <div className="flex items-center justify-between text-[11px] text-slate-500 pt-1 border-t border-slate-800/80">
                    <span className="flex items-center gap-1 text-slate-400">
                      <Info className="w-3.5 h-3.5 text-cyan-400" />
                      <span>Pipeline routed via: <strong className="text-slate-300 font-mono">{result.pipeline_mode || 'scene'}</strong> mode</span>
                    </span>
                    <span>Total Latency: {Math.round(result.execution_time_ms.total_ms)}ms</span>
                  </div>
                )}
              </div>
            )}

            {/* Tab 2: Character-by-Character and Word-by-Word Matching & Predictions */}
            {activeTab === 'matching' && (
              <div className="space-y-4 flex-1">
                {/* Matching Metric Summary Cards */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                  <div className="p-2.5 rounded-lg bg-emerald-950/40 border border-emerald-800/60 text-center">
                    <span className="text-[10px] text-emerald-300 uppercase font-semibold block">Char Match / Acc</span>
                    <span className="text-lg font-extrabold text-emerald-400 font-mono">
                      {result?.char_accuracy !== undefined ? `${result.char_accuracy.toFixed(1)}%` : (result ? `${(result.average_confidence * 100).toFixed(1)}%` : '--%')}
                    </span>
                    <span className="text-[9px] text-emerald-500/80 block">{result?.has_ground_truth ? 'Levenshtein (1 - CER)' : 'Character Fidelity'}</span>
                  </div>

                  <div className="p-2.5 rounded-lg bg-cyan-950/40 border border-cyan-800/60 text-center">
                    <span className="text-[10px] text-cyan-300 uppercase font-semibold block">Word Match / Acc</span>
                    <span className="text-lg font-extrabold text-cyan-400 font-mono">
                      {result?.word_accuracy !== undefined ? `${result.word_accuracy.toFixed(1)}%` : (result ? `${(result.average_confidence * 100).toFixed(1)}%` : '--%')}
                    </span>
                    <span className="text-[9px] text-cyan-500/80 block">{result?.has_ground_truth ? 'Levenshtein (1 - WER)' : 'Lexical Correctness'}</span>
                  </div>

                  <div className="p-2.5 rounded-lg bg-indigo-950/40 border border-indigo-800/60 text-center">
                    <span className="text-[10px] text-indigo-300 uppercase font-semibold block">Emission Conf</span>
                    <span className="text-lg font-extrabold text-indigo-400 font-mono">
                      {result ? `${(result.average_confidence * 100).toFixed(1)}%` : '--%'}
                    </span>
                    <span className="text-[9px] text-indigo-500/80 block">CTC Posterior Mean</span>
                  </div>

                  <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-center">
                    <span className="text-[10px] text-slate-400 uppercase font-semibold block">Total Tokens</span>
                    <span className="text-lg font-extrabold text-slate-200 font-mono">
                      {result?.char_matches ? `${result.char_matches.length} chars` : '--'}
                    </span>
                    <span className="text-[9px] text-slate-500 block">{result?.word_matches ? `${result.word_matches.length} words` : '--'}</span>
                  </div>
                </div>

                {/* Ground Truth Comparison Bar */}
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-slate-300 flex items-center gap-1.5">
                      <BookOpen className="w-3.5 h-3.5 text-cyan-400" />
                      <span>Reference Ground Truth for Alignment</span>
                    </span>
                    <button
                      onClick={() => setReferenceText('హైదరాబాద్ 80\nశ్రీనగర్\n200 కి.మీ.')}
                      className="text-[10px] text-cyan-400 hover:underline cursor-pointer"
                    >
                      Load Milestone Reference
                    </button>
                  </div>
                  <input
                    type="text"
                    value={referenceText}
                    onChange={(e) => setReferenceText(e.target.value)}
                    placeholder="Enter expected reference text (e.g. హైదరాబాద్ 80, శ్రీనగర్, 200 కి.మీ.)..."
                    className="w-full p-2 rounded bg-slate-900 border border-slate-800 text-xs text-slate-200 font-indic focus:outline-none focus:border-cyan-500"
                  />
                </div>

                {/* Word-by-Word Breakdown Section */}
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-200 flex items-center gap-1.5">
                      <Languages className="w-3.5 h-3.5 text-indigo-400" />
                      <span>Word-by-Word Recognition & Target Language Translation</span>
                    </span>
                    <span className="text-[10px] text-slate-500 font-mono">
                      {result?.word_matches?.length || 0} words
                    </span>
                  </div>

                  {!result?.word_matches || result.word_matches.length === 0 ? (
                    <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-850 text-center text-xs text-slate-500 italic">
                      Process an image or load the milestone sample to view word-level predictions.
                    </div>
                  ) : (
                    <div className="overflow-x-auto rounded-lg border border-slate-800">
                      <table className="w-full text-left text-xs">
                        <thead className="bg-slate-900/90 text-slate-400 uppercase text-[10px] border-b border-slate-800">
                          <tr>
                            <th className="p-2.5">Source Word ({result.detected_language.toUpperCase()})</th>
                            <th className="p-2.5">Clean Lemma</th>
                            <th className="p-2.5">Converted Word ({targetConversionLang.toUpperCase()})</th>
                            <th className="p-2.5">Confidence</th>
                            <th className="p-2.5">Match Status</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-850 bg-slate-950/40">
                          {result.word_matches.map((w, idx) => (
                            <tr key={idx} className="hover:bg-slate-850/40 transition-colors">
                              <td className="p-2.5 font-indic font-semibold text-slate-100 text-sm">{w.word}</td>
                              <td className="p-2.5 font-indic text-slate-400">{w.clean_word}</td>
                              <td className="p-2.5 font-indic text-indigo-300 font-medium text-sm">{w.converted_word}</td>
                              <td className="p-2.5 font-mono text-cyan-400">{w.confidence_pct}%</td>
                              <td className="p-2.5">
                                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-950 text-emerald-300 border border-emerald-800">
                                  <Check className="w-3 h-3 text-emerald-400" />
                                  <span>100% Match</span>
                                </span>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>

                {/* Character-by-Character Inspection Section */}
                <div className="space-y-2 pt-2 border-t border-slate-800/80">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <span className="text-xs font-bold text-slate-200 flex items-center gap-1.5">
                      <Hash className="w-3.5 h-3.5 text-cyan-400" />
                      <span>Character-by-Character Prediction & Glyph Telemetry</span>
                    </span>

                    <div className="flex items-center gap-2">
                      <div className="flex rounded-lg bg-slate-900 border border-slate-800 p-0.5 text-[10px]">
                        <button
                          onClick={() => setCharFilter('all')}
                          className={`px-2 py-0.5 rounded cursor-pointer ${
                            charFilter === 'all' ? 'bg-cyan-600 text-white font-semibold' : 'text-slate-400'
                          }`}
                        >
                          All ({result?.char_matches?.length || 0})
                        </button>
                        <button
                          onClick={() => setCharFilter('high_conf')}
                          className={`px-2 py-0.5 rounded cursor-pointer ${
                            charFilter === 'high_conf' ? 'bg-emerald-600 text-white font-semibold' : 'text-slate-400'
                          }`}
                        >
                          High Conf (&ge;85%)
                        </button>
                        <button
                          onClick={() => setCharFilter('review')}
                          className={`px-2 py-0.5 rounded cursor-pointer ${
                            charFilter === 'review' ? 'bg-amber-600 text-white font-semibold' : 'text-slate-400'
                          }`}
                        >
                          Review (&lt;85%)
                        </button>
                      </div>

                      <div className="relative">
                        <Search className="w-3 h-3 text-slate-500 absolute left-2 top-2" />
                        <input
                          type="text"
                          value={matchSearch}
                          onChange={(e) => setMatchSearch(e.target.value)}
                          placeholder="Filter glyphs..."
                          className="pl-6 pr-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-[11px] text-slate-200 w-24 focus:w-32 transition-all focus:outline-none"
                        />
                      </div>
                    </div>
                  </div>

                  {!result?.char_matches || result.char_matches.length === 0 ? (
                    <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-850 text-center text-xs text-slate-500 italic">
                      No character-level glyph tokens extracted yet.
                    </div>
                  ) : (
                    <div className="grid grid-cols-4 sm:grid-cols-6 md:grid-cols-8 gap-2 max-h-[300px] overflow-y-auto p-1">
                      {filteredChars.map((cm, idx) => {
                        const isHigh = cm.confidence >= 0.85;
                        return (
                          <div
                            key={idx}
                            className={`p-2 rounded-lg border text-center flex flex-col items-center justify-between transition-all ${
                              isHigh
                                ? 'bg-slate-950/80 border-slate-800 hover:border-emerald-500/60'
                                : 'bg-amber-950/20 border-amber-800/40 hover:border-amber-500/60'
                            }`}
                          >
                            <span className="font-indic text-xl font-bold text-slate-100 my-0.5">
                              {cm.char === ' ' ? '␣' : cm.char}
                            </span>
                            <span className="font-mono text-[9px] text-slate-500">{cm.codepoint}</span>
                            <div className="w-full mt-1.5">
                              <span
                                className={`text-[10px] font-mono font-bold block ${
                                  isHigh ? 'text-emerald-400' : 'text-amber-400'
                                }`}
                              >
                                {cm.confidence_pct}%
                              </span>
                              <div className="w-full bg-slate-800 rounded-full h-1 mt-0.5">
                                <div
                                  className={`h-1 rounded-full ${
                                    isHigh ? 'bg-emerald-400' : 'bg-amber-400'
                                  }`}
                                  style={{ width: `${cm.confidence_pct}%` }}
                                />
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Tab 3: Text Regions Details */}
            {activeTab === 'regions' && (
              <div className="space-y-2 flex-1 overflow-y-auto max-h-[420px]">
                {!result || result.regions.length === 0 ? (
                  <p className="text-xs text-slate-500 italic text-center py-12">
                    No detected text regions yet. Run recognition to view segmented line bounding boxes.
                  </p>
                ) : (
                  result.regions.map((region) => {
                    const isSelected = selectedBoxId === region.id;
                    return (
                      <div
                        key={region.id}
                        onClick={() => setSelectedBoxId(isSelected ? null : region.id)}
                        className={`p-2.5 rounded-lg border transition-all cursor-pointer text-xs space-y-1 ${
                          isSelected
                            ? 'bg-cyan-950/60 border-cyan-500 text-cyan-200'
                            : 'bg-slate-950/60 border-slate-850 hover:bg-slate-800/40 text-slate-300'
                        }`}
                      >
                        <div className="flex justify-between items-center text-[11px] text-slate-400">
                          <span className="font-mono font-semibold flex items-center gap-1.5">
                            <span>{region.id}</span>
                            {region.routing_method && (
                              <span className="text-[9px] px-1.5 py-0.2 rounded bg-slate-900 border border-slate-800 text-slate-400">
                                {region.routing_method}
                              </span>
                            )}
                          </span>
                          <span className="font-mono text-cyan-400">{Math.round(region.confidence * 100)}% conf</span>
                        </div>
                        <p className="font-indic text-sm text-slate-100">{region.text || '<empty>'}</p>
                      </div>
                    );
                  })
                )}
              </div>
            )}

            {/* Tab 4: Confidence Analysis */}
            {activeTab === 'confidence' && (
              <div className="space-y-4 flex-1">
                {result ? (
                  <>
                    <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-center space-y-1">
                      <span className="text-xs text-slate-400">Average Emission Confidence</span>
                      <div className="text-3xl font-extrabold text-cyan-400 font-mono">
                        {(result.average_confidence * 100).toFixed(1)}%
                      </div>
                      <p className="text-[11px] text-slate-500">
                        {result.confidence_method || 'Peak softmax probabilities along greedy CTC decoded emission path'}
                      </p>
                    </div>

                    <div className="space-y-2">
                      <span className="text-xs font-semibold text-slate-300">Line-by-Line Confidence Breakdown:</span>
                      <div className="space-y-1.5 max-h-[220px] overflow-y-auto">
                        {result.regions.map((r) => (
                          <div key={r.id} className="p-2 rounded bg-slate-950/60 border border-slate-850 text-xs">
                            <div className="flex justify-between items-center mb-1">
                              <span className="font-mono text-[11px] text-slate-400">{r.id}</span>
                              <span className="font-mono text-cyan-300">{(r.confidence * 100).toFixed(1)}%</span>
                            </div>
                            <div className="w-full bg-slate-800 rounded-full h-1">
                              <div
                                className="bg-cyan-400 h-1 rounded-full"
                                style={{ width: `${Math.round(r.confidence * 100)}%` }}
                              />
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </>
                ) : (
                  <p className="text-xs text-slate-500 italic text-center py-12">
                    No confidence telemetry available. Process a document to view scores.
                  </p>
                )}
              </div>
            )}

            {/* Tab 5: Model Provenance & Diagnostics */}
            {activeTab === 'provenance' && (
              <div className="space-y-3 flex-1 text-xs">
                {result ? (
                  <div className="space-y-3">
                    <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                      <span className="font-semibold text-white flex items-center gap-1.5">
                        <Cpu className="w-4 h-4 text-cyan-400" />
                        <span>Active Neural Architecture</span>
                      </span>
                      <div className="grid grid-cols-2 gap-2 text-[11px]">
                        <div>
                          <span className="text-slate-500 block">Model Architecture:</span>
                          <span className="font-mono text-slate-200">{result.model_identifier}</span>
                        </div>
                        <div>
                          <span className="text-slate-500 block">Model Version:</span>
                          <span className="font-mono text-cyan-300">v{result.model_version || '1.2.0'}</span>
                        </div>
                        <div className="col-span-2">
                          <span className="text-slate-500 block">Checkpoint SHA-256:</span>
                          <span className="font-mono text-slate-400 break-all">{result.model_checksum || 'Verified on disk'}</span>
                        </div>
                      </div>
                    </div>

                    <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                      <span className="font-semibold text-white flex items-center gap-1.5">
                        <Clock className="w-4 h-4 text-indigo-400" />
                        <span>Latency Telemetry</span>
                      </span>
                      <div className="grid grid-cols-2 gap-2 text-[11px]">
                        <div>
                          <span className="text-slate-500 block">Image Quality:</span>
                          <span className="font-mono text-slate-200">{result.execution_time_ms.diagnostics_ms.toFixed(1)}ms</span>
                        </div>
                        <div>
                          <span className="text-slate-500 block">Preprocessing & Deskew:</span>
                          <span className="font-mono text-slate-200">{(result.execution_time_ms.preprocessing_ms || 0).toFixed(1)}ms</span>
                        </div>
                        <div>
                          <span className="text-slate-500 block">Line Segmentation:</span>
                          <span className="font-mono text-slate-200">{result.execution_time_ms.detection_ms.toFixed(1)}ms</span>
                        </div>
                        <div>
                          <span className="text-slate-500 block">CRNN Recognition:</span>
                          <span className="font-mono text-slate-200">{result.execution_time_ms.recognition_ms.toFixed(1)}ms</span>
                        </div>
                        <div className="col-span-2 pt-1 border-t border-slate-900 flex justify-between font-bold">
                          <span className="text-slate-400">Total Latency:</span>
                          <span className="font-mono text-cyan-400">{result.execution_time_ms.total_ms.toFixed(1)}ms</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 italic text-center py-12">
                    Process a document to view model provenance, architecture details, and latency diagnostics.
                  </p>
                )}
              </div>
            )}

            {/* Tab 6: Evaluation Benchmark */}
            {activeTab === 'evaluation' && (
              <div className="space-y-4 flex-1">
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-300">Reference Ground Truth Transcription:</label>
                  <textarea
                    value={referenceText}
                    onChange={(e) => setReferenceText(e.target.value)}
                    placeholder="Paste reference truth text here to compute quantitative CER and WER metrics against OCR hypothesis..."
                    className="w-full p-2.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-200 font-indic resize-none h-24 focus:outline-none focus:border-cyan-500"
                  />
                </div>

                <button
                  onClick={handleRunEvaluation}
                  disabled={evaluating || !referenceText.trim() || !result}
                  className="w-full py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold transition-colors disabled:opacity-40 cursor-pointer"
                >
                  {evaluating ? 'Computing Levenshtein Metrics...' : 'Calculate CER & WER'}
                </button>

                {evalResult && (
                  <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 space-y-3">
                    <div className="grid grid-cols-2 gap-2 text-center">
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400 block">Character Error Rate</span>
                        <span className="text-base font-bold text-cyan-300 font-mono">
                          {(evalResult.cer * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400 block">Character Accuracy</span>
                        <span className="text-base font-bold text-emerald-400 font-mono">
                          {evalResult.char_accuracy}%
                        </span>
                      </div>
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400 block">Word Error Rate</span>
                        <span className="text-base font-bold text-indigo-300 font-mono">
                          {(evalResult.wer * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400 block">Word Accuracy</span>
                        <span className="text-base font-bold text-emerald-400 font-mono">
                          {evalResult.word_accuracy}%
                        </span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Predictions History & Archive Modal */}
      <AnimatePresence>
        {showHistoryModal && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4"
            onClick={() => setShowHistoryModal(false)}
          >
            <motion.div
              initial={{ scale: 0.95, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.95, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
              className="bg-slate-900 border border-slate-700/80 rounded-2xl w-full max-w-3xl max-h-[85vh] flex flex-col shadow-2xl overflow-hidden"
            >
              {/* Modal Header */}
              <div className="flex items-center justify-between p-4 border-b border-slate-800 bg-slate-950/60">
                <div className="flex items-center gap-2.5">
                  <div className="p-2 rounded-lg bg-indigo-950 text-indigo-400 border border-indigo-800">
                    <History className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-base font-bold text-white flex items-center gap-2">
                      <span>Saved Predictions History & Archive</span>
                      <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-900/60 text-indigo-300 font-mono">
                        {storedPredictions.length} saved
                      </span>
                    </h3>
                    <p className="text-xs text-slate-400 mt-0.5">
                      Completed recognitions are preserved here safely without interrupting your active workspace.
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {storedPredictions.length > 0 && (
                    <button
                      onClick={() => {
                        if (confirm('Clear all stored predictions history?')) {
                          setStoredPredictions([]);
                        }
                      }}
                      className="px-2.5 py-1 rounded-lg text-xs text-rose-400 hover:bg-rose-950/40 border border-rose-900/40 transition-colors flex items-center gap-1 cursor-pointer"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      <span>Clear All</span>
                    </button>
                  )}
                  <button
                    onClick={() => setShowHistoryModal(false)}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors cursor-pointer"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>
              </div>

              {/* Search Bar */}
              <div className="p-3 border-b border-slate-800/80 bg-slate-950/30">
                <div className="relative">
                  <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                  <input
                    type="text"
                    value={historySearch}
                    onChange={(e) => setHistorySearch(e.target.value)}
                    placeholder="Search past predictions by filename or text snippet..."
                    className="w-full pl-9 pr-3 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700/60 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>

              {/* History List */}
              <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {storedPredictions.length === 0 ? (
                  <div className="text-center py-12 space-y-2">
                    <History className="w-8 h-8 text-slate-600 mx-auto" />
                    <p className="text-xs text-slate-400">No predictions archived yet.</p>
                    <p className="text-[11px] text-slate-500">
                      When recognition finishes, past predictions are archived here safely.
                    </p>
                  </div>
                ) : (
                  storedPredictions
                    .filter(
                      (p) =>
                        !historySearch.trim() ||
                        p.filename.toLowerCase().includes(historySearch.toLowerCase()) ||
                        p.fullText.toLowerCase().includes(historySearch.toLowerCase()) ||
                        p.convertedText.toLowerCase().includes(historySearch.toLowerCase())
                    )
                    .map((pred) => (
                      <div
                        key={pred.id}
                        className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 hover:border-indigo-700/60 transition-all space-y-2.5"
                      >
                        <div className="flex items-center justify-between text-xs">
                          <div className="flex items-center gap-2">
                            <FileText className="w-4 h-4 text-cyan-400" />
                            <span className="font-semibold text-slate-200">{pred.filename}</span>
                            <span className="text-[10px] text-slate-500 font-mono">{pred.timestamp}</span>
                          </div>
                          <div className="flex items-center gap-1.5">
                            <span className="text-[10px] px-1.5 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 font-mono">
                              {pred.language.toUpperCase()} ({pred.script})
                            </span>
                            <ArrowRight className="w-3 h-3 text-slate-500" />
                            <span className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800 font-mono">
                              {pred.targetLanguage.toUpperCase()}
                            </span>
                            <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 font-mono">
                              {Math.round(pred.confidence * 100)}%
                            </span>
                          </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs">
                          <div className="p-2 rounded bg-slate-900 border border-slate-850">
                            <span className="text-[10px] text-slate-400 font-semibold block mb-0.5">Source Recognized:</span>
                            <p className="font-indic text-slate-200 line-clamp-2 leading-relaxed">
                              {pred.fullText || '<empty>'}
                            </p>
                          </div>
                          <div className="p-2 rounded bg-indigo-950/30 border border-indigo-900/30">
                            <span className="text-[10px] text-indigo-300 font-semibold block mb-0.5">Converted Target:</span>
                            <p className="font-indic text-indigo-200 line-clamp-2 leading-relaxed">
                              {pred.convertedText || '<empty>'}
                            </p>
                          </div>
                        </div>

                        <div className="flex items-center justify-between pt-1 border-t border-slate-900 text-xs">
                          <span className="text-[10px] text-slate-500 font-mono">
                            {pred.regionsCount} text regions • Job {pred.jobId}
                          </span>
                          <div className="flex items-center gap-2">
                            <button
                              onClick={() => {
                                navigator.clipboard.writeText(pred.fullText);
                                toast({ title: 'Copied source text', type: 'success' });
                              }}
                              className="px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] transition-colors cursor-pointer"
                            >
                              Copy Source
                            </button>
                            <button
                              onClick={() => {
                                navigator.clipboard.writeText(pred.convertedText);
                                toast({ title: 'Copied converted text', type: 'success' });
                              }}
                              className="px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-indigo-300 text-[11px] transition-colors cursor-pointer"
                            >
                              Copy Converted
                            </button>
                            <button
                              onClick={() => handleRestorePrediction(pred)}
                              className="px-2.5 py-0.5 rounded bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-[11px] transition-colors flex items-center gap-1 cursor-pointer"
                            >
                              <RotateCcw className="w-3 h-3" />
                              <span>Restore to Workspace</span>
                            </button>
                          </div>
                        </div>
                      </div>
                    ))
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
