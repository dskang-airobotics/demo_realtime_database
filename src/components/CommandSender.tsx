"use client";

import { useState } from "react";
import { sendCommand, Command } from "@/lib/database";

interface CommandSenderProps {
  pcId: string;
}

export default function CommandSender({ pcId }: CommandSenderProps) {
  const [command, setCommand] = useState<Command | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!command) return;

    setIsLoading(true);
    setMessage("");

    try {
      await sendCommand(pcId, command);
      setMessage("명령어가 성공적으로 전송되었습니다!");
      setCommand(null);
    } catch (error) {
      console.error("Error sending command:", error);
      setMessage("명령어 전송 중 오류가 발생했습니다.");
    } finally {
      setIsLoading(false);
    }
  };

  const predefinedCommands = [
    {
      type: "ng->ok",
      partId: "part1",
      lotId: "lot1",
      lotNumber: "1",
      lotDate: "20250101010101",
      datetime: "20250101010101",
      modifiedBy: "user1",
      modifiedAt: "20250101010101",
      comments: "ng->ok 버튼 클릭",
    },
    {
      type: "ok->ng",
      partId: "part2",
      lotId: "lot2",
      lotNumber: "2",
      lotDate: "20250202020202",
      datetime: "20250101010101",
      modifiedBy: "user2",
      modifiedAt: "20250101010101",
      comments: "ok->ng 버튼 클릭",
    },
  ];

  const handlePredefinedCommand = (cmd: Command) => {
    setCommand(cmd);
  };

  return (
    <div className="max-w-2xl mx-auto p-6 bg-white rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        PC 명령어 전송기
      </h2>

      <div className="mb-6">
        <p className="text-sm text-gray-600 mb-2">
          대상 PC: <span className="font-semibold text-blue-600">{pcId}</span>
        </p>
      </div>

      {/* 미리 정의된 명령어 버튼들 */}
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-700 mb-3">
          빠른 명령어
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {predefinedCommands.map((cmd, index) => (
            <button
              key={index}
              onClick={() => handlePredefinedCommand(cmd)}
              className="p-3 text-left border border-gray-200 rounded-lg hover:bg-gray-50 hover:border-blue-300 transition-colors"
            >
              <div className="font-medium text-gray-800">{cmd.type}</div>
              <div className="text-sm text-gray-600">{cmd.comments}</div>
              {cmd.partId &&
                cmd.lotId &&
                cmd.lotNumber &&
                cmd.lotDate &&
                cmd.datetime &&
                cmd.modifiedBy &&
                cmd.modifiedAt &&
                cmd.comments && (
                  <div className="text-xs text-gray-500 mt-1">
                    Args: {cmd.partId}, {cmd.lotId}, {cmd.lotNumber},{" "}
                    {cmd.lotDate}, {cmd.datetime}, {cmd.modifiedBy},{" "}
                    {cmd.modifiedAt}, {cmd.comments}
                  </div>
                )}
            </button>
          ))}
        </div>
      </div>

      {/* 명령어 입력 폼 */}
      <form onSubmit={handleSubmit} className="space-y-4">
        <button
          type="submit"
          disabled={isLoading || !command}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? "전송 중..." : "명령어 전송"}
        </button>
      </form>

      {message && (
        <div
          className={`mt-4 p-3 rounded-md ${
            message.includes("성공")
              ? "bg-green-100 text-green-800 border border-green-200"
              : "bg-red-100 text-red-800 border border-red-200"
          }`}
        >
          {message}
        </div>
      )}
    </div>
  );
}
