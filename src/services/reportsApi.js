function resolveApiBaseUrl() {
  const configuredBaseUrl = process.env.REACT_APP_API_BASE_URL?.trim();
  if (configuredBaseUrl) {
    return configuredBaseUrl.replace(/\/$/, "");
  }

  return "http://127.0.0.1:8000";
}

const API_BASE_URL = resolveApiBaseUrl();

async function parseApiResponse(response, fallbackMessage) {
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : { detail: await response.text() };

  if (!response.ok) {
    throw new Error(data.detail || fallbackMessage);
  }

  return data;
}

export async function getReports({
  page = 1,
  pageSize = 200,
  status,
  q,
  sortBy = "created_at",
  sortOrder = "desc",
} = {}) {
  const params = new URLSearchParams({
    page: page.toString(),
    page_size: pageSize.toString(),
    sort_by: sortBy,
    sort_order: sortOrder,
  });

  if (status) params.append("status", status);
  if (q) params.append("q", q);

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/reports/?${params}`, { method: "GET" });
  } catch {
    throw new Error("Unable to reach reports service. Check that backend is running.");
  }

  return parseApiResponse(response, "Failed to fetch reports");
}

export async function updateReport(reportId, updateData) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/reports/${reportId}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(updateData),
    });
  } catch {
    throw new Error("Unable to reach reports service. Check that backend is running.");
  }

  return parseApiResponse(response, "Failed to update report");
}

export async function deleteReport(reportId) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/reports/${reportId}`, {
      method: "DELETE",
    });
  } catch {
    throw new Error("Unable to reach reports service. Check that backend is running.");
  }

  return parseApiResponse(response, "Failed to delete report");
}
