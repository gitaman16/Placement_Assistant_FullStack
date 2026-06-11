import fs from "fs";
import path from "path";
import mammoth from "mammoth";
import pdf from "pdf-parse/lib/pdf-parse.js";

// Reads a PDF or DOCX file from disk and returns its plain text
const extractText = async (filePath) => {
  const ext = path.extname(filePath).toLowerCase();
  const buffer = fs.readFileSync(filePath);

  if (ext === ".pdf") {
    const data = await pdf(buffer);
    return data.text;
  }

  if (ext === ".docx") {
    const result = await mammoth.extractRawText({ buffer });
    return result.value;
  }

  throw new Error("Unsupported file type");
};

export { extractText };
