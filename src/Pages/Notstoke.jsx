import React from "react";
import { useNavigate } from "react-router-dom";

export default function Notstoke() {
  const navigate = useNavigate();

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow:wght@300;400;500;600;700&display=swap');

        .ns-root {
          min-height: 100vh;
          background: #050808;
          color: #e6efe6;
          font-family: 'Barlow', sans-serif;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 32px;
        }

        .ns-card {
          width: 100%;
          max-width: 760px;
          background: rgba(10, 15, 10, 0.96);
          border: 1px solid rgba(255, 107, 107, 0.22);
          border-radius: 28px;
          box-shadow: 0 30px 80px rgba(0, 0, 0, 0.45);
          padding: 44px 44px 36px;
          position: relative;
          overflow: hidden;
        }

        .ns-card::before {
          content: '';
          position: absolute;
          inset: 0;
          background: radial-gradient(circle at top left, rgba(255, 107, 107, 0.18), transparent 40%);
          pointer-events: none;
        }

        .ns-content {
          position: relative;
          z-index: 1;
        }

        .ns-title {
          font-family: 'Bebas Neue', sans-serif;
          font-size: clamp(34px, 5vw, 58px);
          letter-spacing: 0.06em;
          color: #ff6b6b;
          margin-bottom: 16px;
        }

        .ns-subtitle {
          font-size: 16px;
          line-height: 1.75;
          color: rgba(230, 239, 230, 0.88);
          margin-bottom: 24px;
          max-width: 100%;
        }

        .ns-note {
          display: inline-flex;
          align-items: flex-start;
          gap: 12px;
          background: rgba(255, 107, 107, 0.08);
          border: 1px solid rgba(255, 107, 107, 0.2);
          border-radius: 14px;
          padding: 18px 20px;
          color: rgba(255, 255, 255, 0.78);
          margin-bottom: 28px;
        }

        .ns-note::before {
          content: '⚠';
          font-size: 16px;
          line-height: 1;
          color: #ff6b6b;
        }

        .ns-btn {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          padding: 14px 26px;
          background: #42ff4e;
          color: #050808;
          border-radius: 14px;
          border: none;
          font-weight: 700;
          cursor: pointer;
          transition: transform 0.2s ease, background 0.2s ease;
        }

        .ns-btn:hover {
          transform: translateY(-2px);
          background: #6aff75;
        }

        @media (max-width: 720px) {
          .ns-card {
            padding: 32px 26px 28px;
          }
          .ns-title {
            font-size: clamp(28px, 7vw, 44px);
          }
          .ns-subtitle {
            font-size: 15px;
          }
        }
      `}</style>

      <div className="ns-root">
        <div className="ns-card">
          <div className="ns-content">
            <div className="ns-title">Stroke Not Identified</div>
            <div className="ns-subtitle">
              We couldn't identify a batting stroke from the uploaded frame. Please try another image or adjust the camera framing so the bat and stance are more visible.
            </div>
            <div className="ns-note">
              Make sure the player is captured in a full batting pose with the bat clearly visible in the shot.
            </div>
            <button className="ns-btn" onClick={() => navigate("/picupload")}>Try Again</button>
          </div>
        </div>
      </div>
    </>
  );
}
