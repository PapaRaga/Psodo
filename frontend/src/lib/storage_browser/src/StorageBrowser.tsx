import { createStorageBrowser } from "@aws-amplify/ui-react-storage/browser";
import "@aws-amplify/ui-react-storage/styles.css";
import { useEffect, useState } from "react";

interface StorageFile {
  key: string;
  filename: string;
  size: number;
  lastModified: string;

  importing?: boolean;
  imported?: boolean;
  error?: string;
}

const { StorageBrowser: AmplifyStorageBrowser } = createStorageBrowser({
  config: {
    region: "ap-southeast-2",
    accountId: "732108543213",

    registerAuthListener: () => {
      return () => {};
    },

    listLocations: async () => {
      const response = await fetch(
        "/api/s3/storage-browser/locations",
        {
          credentials: "include",
        }
      );

      if (!response.ok) {
        throw new Error("Unable to load locations");
      }

      return await response.json();
    },

    getLocationCredentials: async ({ scope, permissions }) => {
      const response = await fetch(
        "/api/s3/storage-browser/credentials",
        {
          method: "POST",
          credentials: "include",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            scope,
            permissions,
          }),
        }
      );

      if (!response.ok) {
        throw new Error("Unable to retrieve credentials");
      }

      const credentials = await response.json();

      return {
        credentials: {
          accessKeyId: credentials.accessKeyId,
          secretAccessKey: credentials.secretAccessKey,
          sessionToken: credentials.sessionToken,
          expiration: new Date(credentials.expiration),
        },
      };
    },
  },
});

interface StorageBrowserProps {
    onImportSuccess?: () => void;
}


export default function StorageBrowser({onImportSuccess}: StorageBrowserProps) {
  const [files, setFiles] = useState<StorageFile[]>([]);
  const [selectedFiles, setSelectedFiles] = useState<string[]>([]);
  const [importing, setImporting] = useState(false);
  const [search, setSearch] = useState("");

  const loadFiles = async () => {
    const response = await fetch("/api/s3/storage-browser/files", {
        credentials: "include",
    });

    if (!response.ok) {
        throw new Error("Unable to load files");
    }

    const data = await response.json();

    setFiles(data);
  };

  const toggleSelection = (key: string) => {
    setSelectedFiles((current) =>
      current.includes(key)
        ? current.filter((k) => k !== key)
        : [...current, key]
    );
  };

  const importFile = async (file: StorageFile) => {

    setFiles((currentFiles) =>
      currentFiles.map((f) =>
        f.key === file.key
          ? {
              ...f,
              importing: true,
              error: undefined,
            }
          : f
      )
    );

    const response = await fetch("/api/inputs/import", {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        bucket: "psodo-bucket-files",
        key: file.key,
      }),
    });

    if (!response.ok) {
      const error = await response.json();

      setFiles((currentFiles) =>
        currentFiles.map((f) =>
          f.key === file.key
            ? {
                ...f,
                importing: false,
                error: error.detail,
              }
            : f
        )
      );

      return;
    }

    setFiles((currentFiles) =>
      currentFiles.map((f) =>
        f.key === file.key
          ? {
              ...f,
              importing: false,
              imported: true,
              error: undefined,
            }
          : f
      )
    );
  };

  const importSelectedFiles = async () => {

    setImporting(true);

    try {

      for (const key of selectedFiles) {
        const file = files.find((f) => f.key === key);

        if (!file || file.imported) {
          continue;
        }

        await importFile(file);
      }

      setSelectedFiles([]);

    }finally {
      setImporting(false);
    }

  };

  const sortedFiles = [...files].sort((a, b) =>
    a.filename.localeCompare(b.filename)
  );

  const filteredFiles = sortedFiles.filter((file) =>
    file.filename.toLowerCase().includes(search.toLowerCase())
  );

  onImportSuccess?.();

  useEffect(() => {
      loadFiles();
  }, []);
  return (
    <>
      <AmplifyStorageBrowser />

      <h2>Files available for import ({filteredFiles.length})</h2>

      <input
        type="text"
        placeholder="Search files..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        style={{
            width: "100%",
            padding: "10px 14px",
            marginTop: "12px",
            marginBottom: "16px",
            borderRadius: "8px",
            border: "1px solid #ccc",
            fontSize: "15px",
            boxSizing: "border-box",
        }}
      />

      <div
        style={{
          marginBottom: "16px",
        }}
      >
        <button
          disabled={selectedFiles.length === 0 || importing}
          onClick={importSelectedFiles}
          style={{
            display: "inline-flex",
            alignItems: "center",
            justifyContent: "center",

            padding: "10px 20px",
            borderRadius: "9999px",

            border: "2px solid transparent",

            backgroundColor:
              selectedFiles.length === 0 || importing
                ? "#6b7280"
                : "#1f2937",

            color: "white",

            fontSize: "16px",
            fontWeight: 300,

            cursor:
              selectedFiles.length === 0 || importing
                ? "not-allowed"
                : "pointer",

            transition:
              "background-color 0.2s ease, color 0.2s ease, border-color 0.2s ease",

            opacity:
              selectedFiles.length === 0 || importing
                ? 0.6
                : 1,
          }}
        >
          {importing
            ? "Importing..."
            : `Import Selected (${selectedFiles.length})`}
        </button>
      </div>

      <div
        style={{
            maxHeight: "500px",
            overflowY: "auto",
            border: "1px solid #ddd",
            borderRadius: "8px",
            padding: "12px",
        }}
      >
        <ul style={{listStyle: "none", margin: 0, padding: 0,}}>
          {filteredFiles.map((file) => (
            <li
                key={file.key}
                style={{
                    marginBottom: "12px",
                }}
            >
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "8px",
                  }}
                >
                  {file.imported ? (
                    <span
                      style={{
                        width: "16px",
                        textAlign: "center",
                        color: "green",
                        fontWeight: "bold",
                      }}
                    >
                      ✓
                    </span>
                  ) : (
                    <input
                      type="checkbox"
                      checked={selectedFiles.includes(file.key)}
                      onChange={() => toggleSelection(file.key)}
                    />
                  )}

                  <span>{file.filename}</span>
                </div>

                {file.error && (
                    <div
                        style={{
                            color: "red",
                            fontSize: "0.85rem",
                            marginTop: "4px",
                        }}
                    >
                        {file.error}
                    </div>
                )}
            </li>
          ))}
        </ul>
      </div>
    </>
  );
}
