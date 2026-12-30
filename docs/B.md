# B｜拿到 TGT 之後，Client 怎麼確認連到正確的伺服器？

Team 2 · Kerberos V4 · 契約 1.0.0 · 預計 5 分 30 秒，含兩段測試展示。以下每頁的「投影片」可直接放進簡報，「口說」留在講者備忘稿。

## 第 1 頁　登入後，為什麼還要換票？｜0:00–0:55

**投影片**

- AS 發的 TGT（Ticket-Granting Ticket）供 TGS 驗證。
- TGS 發的服務票（Service Ticket）交給指定的 Server。
- Client 保管票證和對應的工作階段金鑰（Session Key），後續四步不用重送密碼。

**口說**

接續 A 的登入流程。假設 Alice 已經登入，現在想讀取 files 的檔案。手上的 TGT 能直接讓檔案伺服器放行嗎？先看誰能開這張票。AS 把內容封裝給 TGS，因此 Client 可以拿著票去換服務票，檔案伺服器則要等收到屬於自己的票，才能讀取裡面的資料。接下來我會帶大家看四次傳輸。請特別留意兩件事，第一，每一張票交給誰。第二，收到票的一方怎麼確認目前送出請求的人，真的持有對應的金鑰。

*出處：[1] §15.3，書頁 488–490，Table 15.1、Figure 15.2。*

## 第 2 頁　第 3 步，Client 如何證明自己持有金鑰？｜0:55–1:55

**投影片**

- `KRB.TGS_REQ`　Client → TGS
- 目標服務 `files`、原封不動的 TGT、這次新建的驗證器（Authenticator）。
- 驗證器用 `k_ctgs` 加密，內含帳號、位址和 `ts3`。

**口說**

這裡同時傳送兩份密文，畫面上可以分開看。第一份是 AS 發的 TGT，Client 直接轉交。第二份是 Client 剛做好的驗證器。它把 Alice 的帳號、模擬位址和這次提出請求的時間放在一起，用 Client 與 TGS 共用的工作階段金鑰加密。TGS 先打開票，檢查這張票是不是發給自己、時間還有沒有效，再核對服務名稱。通過後，才能使用票裡的金鑰打開驗證器。最後把兩邊的帳號與位址對起來，並確認時間差沒有超過限制。光拿著票，還缺少製作新驗證器所需的金鑰。

*出處：[1] 書頁 488、490–491，Table 15.1(b)、Table 15.2。*

## 第 3 頁　第 4 步，服務票為什麼有兩層加密？｜1:55–3:00

**投影片**

- `KRB.TGS_REP`　TGS → Client
- 內層服務票用 `SERVICE_KEY` 加密，交給 Server。
- 外層回覆用 `k_ctgs` 加密，Client 解開後取得新的 `k_cv` 和服務票。
- 服務票最多存活 120 秒，最晚與 TGT 同時到期。

**口說**

TGS 通過檢查後會建立一把新的工作階段金鑰，讓 Alice 和檔案伺服器之後可以互相驗證。兩邊怎麼拿到同一把金鑰？一份放進服務票，用服務端的長期金鑰封裝。另一份連同服務票放進外層回覆，讓 Client 可以解開。Client 核對服務名稱後保留這把新金鑰，內層票仍維持密文。舉例來說，平常服務票最多能用 120 秒，但如果 Alice 來換票時，TGT 只剩下 10 秒，我們會取兩個到期時間中較早的那個，所以這張服務票也只剩下 10 秒。這條期限規則是我們組內的設定。

*出處：[1] 書頁 488、490–492，Table 15.1(b)、Table 15.2。120 秒與期限上限來自 [2] §5。*

## 第 4 頁　第 5、6 步，Client 也要驗證 Server｜3:00–4:15

**投影片**

- `KRB.AP_REQ`　Client → Server，傳送服務票與新驗證器。
- `KRB.AP_REP`　Server → Client，回傳以 `k_cv` 加密的 `TS5 + 1`。
- Client 本地比對。`True` 才完成，`False` 由 UI 將第 6 筆改為 `PROOF_INVALID`。

**口說**

換到服務票後，Client 會再做一份驗證器，這次用的是剛拿到的 k_cv。Client 也會把時間 TS5 留在自己這邊。Server 收到服務票和驗證器，先驗票，再從驗證器讀出時間，將它加一後加密回傳。假設 Client 留的是 100，預期收到的內容就是 101。這一步讓 Client 也能確認對方持有相同的工作階段金鑰。這裡有個很重要的實作細節。雖然我們用同一個 Python 字典傳資料，Server 只從通過驗證的密文取得 TS5。測試故意把 Client 的本地紀錄改掉，原本的比對會通過，改過的就會失敗。這個比對在本地完成，所以畫面仍然只有六筆傳輸。

*出處：[1] 書頁 488、490–492，Table 15.1(c)、Figure 15.3。UI 失敗處理由 [2] §5.3 規定。*

## 第 5 頁　差一秒，驗證結果就不同｜4:15–5:30

**投影片**

| 條件 | 預期結果 |
|---|---|
| 距到期還有 1 秒 → 到期當秒 | `OK` → `TICKET_EXPIRED` |
| 時差 ±60 秒 → ±61 秒 | `OK` → `CLOCK_SKEW` |
| 服務不符、身分不符 | `SERVICE_UNKNOWN`、`IDENTITY_MISMATCH` |
| 回覆證明不符 | 本地 `False` |

**口說**

先看成功畫面，從第 3 步到第 6 步都有 OK，最後 Client 的比對是 True。接著看拒絕畫面。測到期時，我們每次都建立時間正確的新驗證器，只改接收時間與到期點的關係，避免把兩種錯誤混在一起。提早一秒仍可使用，剛到截止秒就會拒絕。驗證器的規則稍微不同，時差剛好 60 秒仍然可以，61 秒才會失敗。最後看錯誤證明，這時候 Client 回傳 False。畫面下方顯示測試通過，是因為程式確實拒絕了這些請求。目前示範使用測試用登入資料，執行了真正的 AES-GCM 運算。系統只檢查時間窗，沒有維護重播紀錄，因此窗內的重複請求仍有可能被接受。

**展示順序**　先開 [B_01.png](../evidence/B_01.png)，指向 `verify_server = True`。再開 [B_02.png](../evidence/B_02.png)，指向兩個 `TICKET_EXPIRED` 與 `False`。現場重跑指令見 [測試紀錄](../evidence/B.md)。A、D 串接後才改用完整 UI，錄影前更新實測狀態。

*出處：[2] §5.3、§7、§9，以及本組 B 個人測試。*

---

## 交給 D 的流程圖與欄位對照

```mermaid
sequenceDiagram
    participant C as Client
    participant A as AS
    participant T as TGS
    participant V as Server
    C->>A: 1 帳號、TGS ID、TS1
    A->>C: 2 登入金鑰加密的回覆，含 TGT
    C->>T: 3 服務 ID、TGT、驗證器 TS3
    T->>C: 4 k_ctgs 加密的回覆，含服務票
    C->>V: 5 服務票、驗證器 TS5
    V->>C: 6 k_cv 加密的 TS5 + 1
    Note over C: 本地核對 proof，保留六筆事件
```

| 步驟 | Table 15.1 的傳輸與加密範圍 | 契約 1.0.0 的實作對照 |
|---|---|---|
| 1 | Client 明送使用者、TGS 與時間 | `d1["request"]` 僅三欄，不送密碼。A 負責 |
| 2 | 登入金鑰保護外層，TGS 金鑰保護 TGT | `issued_at`、`expires_at` 表示核發時間及期限。解開外層才補 `client_id`。A 負責 |
| 3 | 服務 ID 與 TGT，另有 Client–TGS 金鑰保護的驗證器 | `d3` 為 `service_id, tgt, auth`。`auth` 包含 `client_id, addr, ts3` |
| 4 | 外層含工作階段金鑰、服務 ID、TS4、服務票。票內有 Lifetime4 | 契約外層**另含 expires_at**，`issued_at` 對應 TS4。內票由 `SERVICE_KEY` 保護。Client 解開外層後補 `client_id` |
| 5 | 服務票和 Client–Server 金鑰保護的新驗證器 | `d5` 另帶本機留存的 `ts5`，不列為傳輸欄位。Server 僅依驗證器內的時間產生 proof |
| 6 | Client–Server 金鑰保護遞增後的 TS5 | `proof` 內為 `ts5_plus_1`。本地核對不新增事件 |

**頁碼差異。** 本次附件是第七版 Global Edition。§15.3 從書頁 482（PDF 483）開始，六步表在書頁 488（PDF 489）。書頁 516（PDF 517）是章末題目。契約提到的 P.516 並非本檔六步表，尚未取得課程指定版本與原始作業 PDF 來核定該頁。請 D 保留版次和表號。這份對照只確認 A 的契約設計，A 的正式程式仍待合併實測。

**工程選擇。** AES-256-GCM、Base64、JSON、固定模擬位址、300／120／60 秒、時間窗檢查與單機狀態管理皆依契約。此模擬未建立正式 KDC、網路位址驗證或重播快取。

## 參考資料

1. William Stallings, *Cryptography and Network Security: Principles and Practice*, 7th ed., Global Edition, Pearson, 2017, Chapter 15 “User Authentication”, §15.3 “Kerberos”, pp. 482–492，特別參考 Table 15.1、Figures 15.2–15.3、Table 15.2。使用本次提供的教材。
2. Team 2，[Kerberos V4 與 RSA 共同開發契約](../contract.md)，1.0.0，2026-12-28，第 4–5、7–10 節。
