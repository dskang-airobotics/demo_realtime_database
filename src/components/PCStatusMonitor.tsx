"use client";

import { useState, useEffect } from "react";
import { getCommandsRef } from "@/lib/database";
import { onValue, off } from "firebase/database";

interface PCStatusMonitorProps {
  pcId: string;
}

interface CommandData {
  [key: string]: {
    command: string;
    args: string[];
    timestamp: number;
    status: string;
  };
}

export default function PCStatusMonitor({ pcId }: PCStatusMonitorProps) {
  const [commands, setCommands] = useState<CommandData>({});
  const [isConnected, setIsConnected] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);

  useEffect(() => {
    const commandsRef = getCommandsRef(pcId);

    const unsubscribe = onValue(
      commandsRef,
      (snapshot) => {
        const data = snapshot.val();
        setCommands(data || {});
        setIsConnected(true);
        setLastUpdate(new Date());
      },
      (error) => {
        console.error("Database connection error:", error);
        setIsConnected(false);
      }
    );

    return () => {
      off(commandsRef, "value", unsubscribe);
    };
  }, [pcId]);

  const formatTimestamp = (timestamp: number) => {
    return new Date(timestamp).toLocaleString("ko-KR");
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "pending":
        return "bg-yellow-100 text-yellow-800 border-yellow-200";
      case "processed":
        return "bg-green-100 text-green-800 border-green-200";
      case "error":
        return "bg-red-100 text-red-800 border-red-200";
      default:
        return "bg-gray-100 text-gray-800 border-gray-200";
    }
  };

  const commandEntries = Object.entries(commands).reverse(); // 최신 순으로 정렬

  return (
    <div className="max-w-4xl mx-auto p-6 bg-white rounded-lg shadow-lg">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800">PC 상태 모니터</h2>
        <div className="flex items-center space-x-4">
          <div
            className={`px-3 py-1 rounded-full text-sm font-medium ${
              isConnected
                ? "bg-green-100 text-green-800"
                : "bg-red-100 text-red-800"
            }`}
          >
            {isConnected ? "연결됨" : "연결 끊김"}
          </div>
          {lastUpdate && (
            <div className="text-sm text-gray-500">
              마지막 업데이트: {lastUpdate.toLocaleTimeString("ko-KR")}
            </div>
          )}
        </div>
      </div>

      <div className="mb-4">
        <p className="text-sm text-gray-600">
          모니터링 중인 PC:{" "}
          <span className="font-semibold text-blue-600">{pcId}</span>
        </p>
      </div>

      {commandEntries.length === 0 ? (
        <div className="text-center py-8 text-gray-500">
          <div className="text-4xl mb-2">📡</div>
          <p>아직 전송된 명령어가 없습니다.</p>
          <p className="text-sm">
            위의 명령어 전송기를 사용해서 명령어를 보내보세요.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {commandEntries.map(([key, command]) => (
            <div
              key={key}
              className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <h3 className="font-semibold text-gray-800">
                      {command.command}
                    </h3>
                    <span
                      className={`px-2 py-1 rounded-full text-xs font-medium border ${getStatusColor(
                        command.status
                      )}`}
                    >
                      {command.status}
                    </span>
                  </div>

                  {command.args && command.args.length > 0 && (
                    <div className="mb-2">
                      <span className="text-sm text-gray-600">인수: </span>
                      <span className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">
                        [{command.args.join(", ")}]
                      </span>
                    </div>
                  )}

                  <div className="text-xs text-gray-500">
                    전송 시간: {formatTimestamp(command.timestamp)}
                  </div>
                </div>

                <div className="text-xs text-gray-400 font-mono">{key}</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
