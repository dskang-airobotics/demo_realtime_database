"use client";

import { useState } from "react";
import CommandSender from "@/components/CommandSender";
import PCStatusMonitor from "@/components/PCStatusMonitor";

export default function Home() {
  const [pcId, setPcId] = useState("PC-001");
  const [activeTab, setActiveTab] = useState<"send" | "monitor">("send");

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto px-4">
        {/* 헤더 */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Firebase PC 명령어 전송기
          </h1>
          <p className="text-gray-600">
            Firebase Realtime Database를 통해 PC에 명령어를 전송하고 상태를
            모니터링합니다.
          </p>
        </div>

        {/* PC ID 설정 */}
        <div className="max-w-2xl mx-auto mb-8">
          <div className="bg-white rounded-lg shadow-lg p-6">
            <label
              htmlFor="pcId"
              className="block text-sm font-medium text-gray-700 mb-2"
            >
              대상 PC ID
            </label>
            <div className="flex space-x-4">
              <input
                type="text"
                id="pcId"
                value={pcId}
                onChange={(e) => setPcId(e.target.value)}
                placeholder="PC-001"
                className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
              <div className="text-sm text-gray-500 flex items-center">
                기본값: PC-001
              </div>
            </div>
          </div>
        </div>

        {/* 탭 네비게이션 */}
        <div className="max-w-4xl mx-auto mb-6">
          <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg">
            <button
              onClick={() => setActiveTab("send")}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors ${
                activeTab === "send"
                  ? "bg-white text-blue-600 shadow-sm"
                  : "text-gray-600 hover:text-gray-800"
              }`}
            >
              📤 명령어 전송
            </button>
            <button
              onClick={() => setActiveTab("monitor")}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-colors ${
                activeTab === "monitor"
                  ? "bg-white text-blue-600 shadow-sm"
                  : "text-gray-600 hover:text-gray-800"
              }`}
            >
              📡 상태 모니터
            </button>
          </div>
        </div>

        {/* 메인 컨텐츠 */}
        <div className="max-w-4xl mx-auto">
          {activeTab === "send" ? (
            <CommandSender pcId={pcId} />
          ) : (
            <PCStatusMonitor pcId={pcId} />
          )}
        </div>

        {/* 푸터 */}
        <footer className="text-center mt-12 text-gray-500 text-sm">
          <p>Firebase Realtime Database를 사용한 PC 명령어 전송 시스템</p>
          <p className="mt-1">
            대상 경로:{" "}
            <code className="bg-gray-100 px-2 py-1 rounded">
              pc_commands/{pcId}
            </code>
          </p>
        </footer>
      </div>
    </div>
  );
}
