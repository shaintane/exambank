# exambank 題庫格式說明（schema: exambank-v1）

醫事檢驗師國考六科題庫，供學生練習系統、LINE 機器人等程式讀取。

## 資料夾結構

```
exambank/
├── manifest.json                 總目錄（科目、考試、題數、更新時間）
├── schema.md                     本說明
└── subjects/
    └── <科目代碼>/
        ├── <西元年>-<梯次>.json  一次考試一個檔，例如 2024-1.json
        └── media/<西元年>-<梯次>/<題號>-<序號>.png   題目圖片
```

科目代碼：`IMMUNO` 臨床血清免疫學、`BIOCHEM` 臨床生物化學、`MICRO` 臨床微生物學、
`BLOOD` 臨床血液與血庫學、`PATHO` 臨床生理與病理學、`MOLECULAR` 醫學分子檢驗與鏡檢學。

## 考試檔（例：subjects/IMMUNO/2024-1.json）

```json
{
  "schema_version": "exambank-v1",
  "exam_id": "MT-2024-1-IMMUNO",
  "subject_code": "IMMUNO",
  "subject_name": "臨床血清免疫學",
  "year_roc": 113,
  "year_ad": 2024,
  "session": 1,
  "question_count": 80,
  "active_count": 80,
  "questions": [ 題目物件, ... ]
}
```

## 題目物件

| 欄位 | 說明 |
|---|---|
| `id` | 唯一編號，例如 `MT-2024-1-IMMUNO-040` |
| `number` | 原始題號（1–80） |
| `status` | `active` 使用中；`excluded` 排除（不出題，但保留紀錄） |
| `exclude_reason` | 排除原因，`active` 時為 `null` |
| `stem` | 題幹 |
| `options` | `{"A": "...", "B": "...", "C": "...", "D": "..."}` |
| `answer.accepted` | 算對的選項陣列，例如 `["C"]`、`["A","C"]`、`["A","B","C","D"]` |
| `answer.original` | 考選部原公告答案 |
| `answer.scoring` | `single` 單一答案；`multiple_accepted` 分項給分（列出的選項都算對）；`all_accepted` 一律給分 |
| `answer.corrected` | 是否有官方更正 |
| `answer.correction_note` | 更正說明 |
| `media` | 圖片陣列：`[{"file": "media/2024-1/Q040-1.png", "role": "stem"}]`，路徑相對於科目資料夾 |
| `explanation.text` | 解析（Markdown 純文字），尚未撰寫時為空字串 |
| `explanation.status` | `none` 未撰寫；`draft` 草稿待審；`approved` 已審核 |
| `explanation.reviewed_by` / `reviewed_at` | 審核者與時間 |
| `tags.chapter` / `tags.topic` | 章節、主題分類（可為 `null`） |
| `fixes` | 人工修正紀錄陣列（例如轉檔掉字的修正） |

## 給分規則

- 「考選部一律給分」→ `scoring: "all_accepted"`，`accepted` 為 A、B、C、D。
- 「某幾個選項均給分」（分項）→ `scoring: "multiple_accepted"`，`accepted` 只列那幾個選項。
- 練習系統判分：學生所選選項在 `accepted` 之內即算對。

## 排除題

整理時刪除、不適合出題的題目，以 `status: "excluded"` 保留一筆紀錄，題號才對得起來。
原題內容未保留時，`stem` 為 `null`、`options` 為 `{}`。

## 更新流程

新年度考題經 Claude 解析、人工審核後，新增一個考試檔並更新 `manifest.json`；舊檔不需改動。
