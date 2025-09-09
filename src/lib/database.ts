import { ref, push, set, serverTimestamp } from "firebase/database";
import { database } from "./firebase";

export interface Command {
  type: string; // ng->ok, ok->ng
  partId: string;
  lotId: string;
  lotNumber: string;
  lotDate: string;
  datetime: string;
  modifiedBy: string;
  modifiedAt: string;
  comments: string;
}

export const sendCommand = async (
  commandId: string,
  command: Command
): Promise<void> => {
  try {
    // pc_commands/{PC_ID} 경로에 새 메시지 추가
    const commandsRef = ref(database, `commands/${commandId}`);
    const newCommandRef = push(commandsRef);

    await set(newCommandRef, command);
    console.log("명령어가 성공적으로 전송되었습니다:", command);
  } catch (error) {
    console.error("명령어 전송 중 오류 발생:", error);
    throw error;
  }
};

export const getCommandsRef = (commandId: string) => {
  return ref(database, `commands/${commandId}`);
};
