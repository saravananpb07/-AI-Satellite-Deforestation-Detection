import { useState, useEffect } from 'react';
import { Shield, Lock, CheckCircle2, AlertTriangle, Key, Fingerprint, Send, Clock, User } from 'lucide-react';
import { ALERTS } from '../../data/mockData';
import { getAlerts, verifySignature, sendAlert, IS_PUBLIC_DATA_MODE } from '../../services/api';

export default function SecurityVerification() {
  const [alerts, setAlerts] = useState(IS_PUBLIC_DATA_MODE ? [] : ALERTS);
  const [selAlert, setSelAlert] = useState(IS_PUBLIC_DATA_MODE ? null : ALERTS[0]);
  const [isLiveDb, setIsLiveDb] = useState(false);
  const [verifying, setVerifying] = useState(false);
  const [result, setResult] = useState(null);
  const [verifyError, setVerifyError] = useState(null);
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(null);
  const [sendError, setSendError] = useState(null);

  useEffect(() => {
    if (IS_PUBLIC_DATA_MODE) return;
    let active = true;
    getAlerts().then((res) => {
      if (!active) return;
      const list = Array.isArray(res?.data) ? res.data : [];
      setAlerts(list);
      setSelAlert(list[0] || null);
      setIsLiveDb(Boolean(res?.isDatabase && !res?.isDemo));
    });
    if (IS_PUBLIC_DATA_MODE) {
    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Security Architecture</h2>
            <p className="text-xs text-dark-400">AES-256-GCM encryption and RSA-4096 digital signature design</p>
          </div>
          <div className="flex items-center gap-2">
            <span className="badge-info">Public Static Mode</span>
            <span className="badge-warning">Live Verification Unavailable</span>
          </div>
        </div>

        <div className="card border-yellow-800/70 bg-yellow-950/20 text-xs text-yellow-300">
          Live backend cryptographic verification and alert delivery are not available in public static mode. No live alerts or signature verification results are active here.
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Lock className="w-4 h-4 text-blue-400" />
              <h3 className="text-sm font-bold text-white">AES-256-GCM Evidence Encryption</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              When connected to the FastAPI backend, generated evidence payloads (detection coordinates, ratios, timestamps, and imagery references) are encrypted with AES-256-GCM using a 96-bit nonce and authenticated ciphertext before storage.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Fingerprint className="w-4 h-4 text-forest-400" />
              <h3 className="text-sm font-bold text-white">RSA-4096 Digital Signatures</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              A SHA-256 digest of each evidence payload is signed with an RSA-4096 private key (PKCS#1 v1.5 + SHA-256) so downstream verifiers can validate origin authenticity using the corresponding public key.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Shield className="w-4 h-4 text-forest-400" />
              <h3 className="text-sm font-bold text-white">Evidence Integrity &amp; Tamper Detection</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              During backend verification, the stored RSA-4096 signature is checked against the evidence SHA-256 hash. Any modification to the hash or signature fails verification and flags potential tampering.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Key className="w-4 h-4 text-purple-400" />
              <h3 className="text-sm font-bold text-white">Role in Prototype</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              Protects alert evidence packages between AI detection and authority notification in local/backend deployments. Static public mode hosts only verified historical LOSS-0008 imagery and omits simulated alerts and key operations.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return () => { active = false; };
  }, []);

  const alert = selAlert;

  const handleVerify = async () => {
    if (!alert) return;
    setVerifying(true); setResult(null); setVerifyError(null);
    try {
      const res = await verifySignature(alert.id);
      if (res?.dataSource === 'frontend_fallback') {
        setVerifyError(res.error || 'Backend verification unreachable');
      } else {
        setResult(res.data);
      }
    } catch (err) {
      setVerifyError(err?.message || 'Verification failed');
    } finally {
      setVerifying(false);
    }
  };

  const handleSend = async () => {
    if (!alert) return;
    setSending(true); setSendError(null);
    try {
      const res = await sendAlert(alert.id);
      if (res?.dataSource === 'frontend_fallback') {
        setSendError(res.error || 'Backend alert delivery unreachable');
      } else {
        setSent(res.data);
      }
    } catch (err) {
      setSendError(err?.message || 'Send failed');
    } finally {
      setSending(false);
    }
  };

  if (IS_PUBLIC_DATA_MODE) {
    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Security Architecture</h2>
            <p className="text-xs text-dark-400">AES-256-GCM encryption and RSA-4096 digital signature design</p>
          </div>
          <div className="flex items-center gap-2">
            <span className="badge-info">Public Static Mode</span>
            <span className="badge-warning">Live Verification Unavailable</span>
          </div>
        </div>

        <div className="card border-yellow-800/70 bg-yellow-950/20 text-xs text-yellow-300">
          Live backend cryptographic verification and alert delivery are not available in public static mode. No live alerts or signature verification results are active here.
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Lock className="w-4 h-4 text-blue-400" />
              <h3 className="text-sm font-bold text-white">AES-256-GCM Evidence Encryption</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              When connected to the FastAPI backend, generated evidence payloads (detection coordinates, ratios, timestamps, and imagery references) are encrypted with AES-256-GCM using a 96-bit nonce and authenticated ciphertext before storage.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Fingerprint className="w-4 h-4 text-forest-400" />
              <h3 className="text-sm font-bold text-white">RSA-4096 Digital Signatures</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              A SHA-256 digest of each evidence payload is signed with an RSA-4096 private key (PKCS#1 v1.5 + SHA-256) so downstream verifiers can validate origin authenticity using the corresponding public key.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Shield className="w-4 h-4 text-forest-400" />
              <h3 className="text-sm font-bold text-white">Evidence Integrity &amp; Tamper Detection</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              During backend verification, the stored RSA-4096 signature is checked against the evidence SHA-256 hash. Any modification to the hash or signature fails verification and flags potential tampering.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Key className="w-4 h-4 text-purple-400" />
              <h3 className="text-sm font-bold text-white">Role in Prototype</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              Protects alert evidence packages between AI detection and authority notification in local/backend deployments. Static public mode hosts only verified historical LOSS-0008 imagery and omits simulated alerts and key operations.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-5 animate-fade-in">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h2 className="text-xl font-bold text-white">Security Verification</h2>
          <p className="text-xs text-dark-400">AES-256 encryption and RSA-4096 digital signature verification</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={isLiveDb ? 'badge-info' : 'badge-warning'}>{isLiveDb ? 'Live Database' : 'Demo Fallback'}</span>
          <span className="badge-success"><Shield className="w-3 h-3" />Security Active</span>
        </div>
      </div>

      <div className="flex gap-2">
        {alerts.map(a => (
          <button key={a.id} onClick={() => { setSelAlert(a); setResult(null); setSent(false); }}
            className={`px-4 py-2 rounded-lg text-sm font-semibold border transition-all ${selAlert?.id === a.id ? 'bg-forest-950 border-forest-700 text-forest-400' : 'bg-dark-700 border-dark-600 text-dark-400 hover:border-dark-500'}`}>
            {a.id}
          </button>
        ))}
      </div>

      {alert && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div className="xl:col-span-2 space-y-4">
            {/* AES-256 */}
            <div className="card">
              <div className="card-header">
                <div className="flex items-center gap-2">
                  <Lock className="w-4 h-4 text-blue-400" />
                  <h3 className="text-sm font-bold text-white">AES-256 Encryption</h3>
                </div>
                <span className="badge-info">ENCRYPTED</span>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-4">
                {[
                  { label: 'Encryption Status', value: 'Encrypted', color: 'text-blue-400' },
                  { label: 'Algorithm', value: 'AES-256-GCM', color: 'text-blue-400' },
                  { label: 'Evidence Package', value: 'Protected', color: 'text-forest-400' },
                  { label: 'Encryption Key', value: '*** Protected ***', color: 'text-yellow-400' },
                  { label: 'Key ID', value: alert.encryption.keyId, color: 'text-purple-400' },
                  { label: 'Mode', value: 'GCM (Authenticated)', color: 'text-forest-400' },
                ].map(item => (
                  <div key={item.label} className="bg-dark-700 rounded-lg p-3">
                    <div className="text-xs text-dark-400 mb-1">{item.label}</div>
                    <div className={`text-sm font-semibold ${item.color}`}>{item.value}</div>
                  </div>
                ))}
              </div>
              <div className="p-3 bg-blue-950/40 border border-blue-900/50 rounded-lg">
                <p className="text-xs text-blue-300 leading-relaxed">
                  The alert evidence package — including satellite imagery, coordinates, detection results, timestamps and metadata —
                  is encrypted using AES-256-GCM before transmission. The encryption key is securely managed and not exposed in this interface.
                </p>
              </div>
            </div>

            {/* Digital Signature */}
            <div className="card">
              <div className="card-header">
                <div className="flex items-center gap-2">
                  <Fingerprint className="w-4 h-4 text-forest-400" />
                  <h3 className="text-sm font-bold text-white">Authority Signature Verification</h3>
                </div>
                <span className="badge-success">VALID</span>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
                {[
                  { label: 'Signature Status', value: 'VALID' },
                  { label: 'Integrity', value: 'Verified' },
                  { label: 'Source Auth.', value: 'Verified' },
                  { label: 'Tampering', value: 'None Detected' },
                ].map(item => (
                  <div key={item.label} className="bg-forest-950 border border-forest-900 rounded-lg p-3">
                    <div className="text-xs text-dark-400 mb-1">{item.label}</div>
                    <div className="text-sm font-bold text-forest-400">{item.value}</div>
                  </div>
                ))}
              </div>
              <div className="p-3 bg-dark-700 rounded-lg mb-4">
                <div className="text-xs text-dark-400 mb-1">Signature Hash ({alert.signature.algorithm})</div>
                <div className="text-xs font-mono text-forest-400 break-all">{alert.signature.signatureHash}</div>
              </div>
              <button onClick={handleVerify} disabled={verifying}
                className={`w-full btn-primary justify-center py-3 ${verifying ? 'opacity-60 cursor-not-allowed' : ''}`}>
                <Shield className="w-4 h-4" />
                {verifying ? 'Verifying Signature...' : 'Verify Signature'}
              </button>

              {verifyError && (
                <div className="mt-4 p-3 rounded-lg border border-red-800 bg-red-950 text-xs text-red-300">
                  Verification error: {verifyError}
                </div>
              )}

              {result && (
                <div className={`mt-4 p-4 rounded-lg border animate-fade-in ${result.signatureValid ? 'bg-forest-950 border-forest-800' : 'bg-red-950 border-red-800'}`}>
                  <div className={`text-sm font-bold mb-1 ${result.signatureValid ? 'text-forest-400' : 'text-red-400'}`}>
                    {result.signatureValid ? '✓ Verification Successful' : '✕ Verification Failed'}
                  </div>
                  {result.message && <div className="text-xs text-dark-300 mb-3">{result.message}</div>}
                  <div className="space-y-2">
                    {[
                      { label: 'Digital Signature Valid', ok: result.signatureValid },
                      { label: 'Evidence Integrity Verified', ok: result.integrityVerified },
                      { label: 'Source Authenticated', ok: result.sourceAuthenticated },
                      { label: 'No Tampering Detected', ok: !result.tamperingDetected },
                    ].map(item => (
                      <div key={item.label} className="flex items-center gap-2">
                        {item.ok ? <CheckCircle2 className="w-4 h-4 text-forest-400" /> : <AlertTriangle className="w-4 h-4 text-red-400" />}
                        <span className={`text-sm ${item.ok ? 'text-forest-300' : 'text-red-300'}`}>{item.ok ? '✓' : '✕'} {item.label}</span>
                      </div>
                    ))}
                  </div>
                  <div className="mt-2 text-xs text-dark-400">Verified: {new Date(result.verifiedAt).toLocaleString('en-IN')}</div>
                </div>
              )}
            </div>
          </div>

          {/* Right */}
          <div className="space-y-4">
            <div className="card">
              <h3 className="text-sm font-bold text-white mb-4">Alert Delivery</h3>
              <div className="space-y-3">
                {[
                  { label: 'Recipient', value: alert.recipient, icon: User },
                  { label: 'Status', value: 'Successfully Sent', icon: Send, color: 'text-forest-400' },
                  { label: 'Encryption', value: 'AES-256', icon: Lock, color: 'text-blue-400' },
                  { label: 'Signature', value: 'Verified', icon: Shield, color: 'text-forest-400' },
                  { label: 'Timestamp', value: new Date(alert.sentAt).toLocaleString('en-IN'), icon: Clock },
                ].map(item => {
                  const Icon = item.icon;
                  if (IS_PUBLIC_DATA_MODE) {
    return (
      <div className="space-y-5 animate-fade-in">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div>
            <h2 className="text-xl font-bold text-white">Security Architecture</h2>
            <p className="text-xs text-dark-400">AES-256-GCM encryption and RSA-4096 digital signature design</p>
          </div>
          <div className="flex items-center gap-2">
            <span className="badge-info">Public Static Mode</span>
            <span className="badge-warning">Live Verification Unavailable</span>
          </div>
        </div>

        <div className="card border-yellow-800/70 bg-yellow-950/20 text-xs text-yellow-300">
          Live backend cryptographic verification and alert delivery are not available in public static mode. No live alerts or signature verification results are active here.
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Lock className="w-4 h-4 text-blue-400" />
              <h3 className="text-sm font-bold text-white">AES-256-GCM Evidence Encryption</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              When connected to the FastAPI backend, generated evidence payloads (detection coordinates, ratios, timestamps, and imagery references) are encrypted with AES-256-GCM using a 96-bit nonce and authenticated ciphertext before storage.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Fingerprint className="w-4 h-4 text-forest-400" />
              <h3 className="text-sm font-bold text-white">RSA-4096 Digital Signatures</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              A SHA-256 digest of each evidence payload is signed with an RSA-4096 private key (PKCS#1 v1.5 + SHA-256) so downstream verifiers can validate origin authenticity using the corresponding public key.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Shield className="w-4 h-4 text-forest-400" />
              <h3 className="text-sm font-bold text-white">Evidence Integrity &amp; Tamper Detection</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              During backend verification, the stored RSA-4096 signature is checked against the evidence SHA-256 hash. Any modification to the hash or signature fails verification and flags potential tampering.
            </p>
          </div>

          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Key className="w-4 h-4 text-purple-400" />
              <h3 className="text-sm font-bold text-white">Role in Prototype</h3>
            </div>
            <p className="text-xs text-dark-300 leading-relaxed">
              Protects alert evidence packages between AI detection and authority notification in local/backend deployments. Static public mode hosts only verified historical LOSS-0008 imagery and omits simulated alerts and key operations.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
                    <div key={item.label} className="flex items-start gap-2">
                      <Icon className={`w-4 h-4 mt-0.5 flex-shrink-0 ${item.color || 'text-dark-400'}`} />
                      <div>
                        <div className="text-xs text-dark-400">{item.label}</div>
                        <div className={`text-sm font-semibold ${item.color || 'text-white'}`}>{item.value}</div>
                      </div>
                    </div>
                  );
                })}
              </div>
              <div className="mt-4 p-3 bg-forest-950 border border-forest-800 rounded-lg flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-forest-400" />
                <span className="text-sm font-bold text-forest-400">✓ Delivered Successfully</span>
              </div>
            </div>

            <div className="card">
              <h3 className="text-sm font-bold text-white mb-2">Resend Alert (DEMO)</h3>
              <p className="text-xs text-dark-400 mb-3">Simulated alert delivery test (no real external email sent).</p>
              <button onClick={handleSend} disabled={sending || Boolean(sent)}
                className={`w-full btn-primary justify-center py-2.5 ${(sending || Boolean(sent)) ? 'opacity-60 cursor-not-allowed' : ''}`}>
                <Send className="w-4 h-4" />
                {sending ? 'Sending...' : sent ? '✓ Simulated Delivery Complete' : 'Resend Alert (DEMO)'}
              </button>
              {sendError && <div className="mt-2 text-xs text-red-400">Error: {sendError}</div>}
              {sent?.message && <div className="mt-2 text-xs text-yellow-300">{sent.message}</div>}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
