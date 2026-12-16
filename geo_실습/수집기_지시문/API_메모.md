# ChatGPT API 메모 (Codex가 추측하지 않도록 읽게 하는 자료)

공식 문서 기준 요약입니다. 모르는 값은 추측하지 말고 공식 문서(developers.openai.com/api/docs)를 확인합니다.

## 요청
- 주소: POST https://api.openai.com/v1/responses
- 헤더: Content-Type: application/json / Authorization: Bearer (API 키)
- 본문(JSON)

| 값 | 설명 | 예 |
|---|---|---|
| model | 모델 이름. 수집기에서는 드롭다운으로 고른다 | gpt-6.1-terra |
| input | 질문 문장 | 명동역 근처에 어떤 호텔이 있나요? |
| instructions | 답변 방식 지시 (답변 언어 지정에 사용) | 한국어로 답해 주세요. |
| tools | 웹검색을 켤 때만 넣는다 | 아래 참고 |
| max_output_tokens | 답변 길이 상한 (비우면 넣지 않는다) | 2000 |

웹검색 tools 항목
```json
{"type":"web_search","search_context_size":"medium","user_location":{"type":"approximate","country":"KR"}}
```
- search_context_size: low · medium(기본) · high
- user_location.country: 두 글자 국가 코드(KR·US·JP·CN·GB 등)

모델 드롭다운에 넣을 값 (모두 웹검색 지원)
- gpt-6.3-astra (플래그십) · gpt-6.2-sol (균형) · gpt-6.1-terra (소형·빠름, 기본값) · gpt-6-luna (저가·대량)

## 응답에서 읽을 값
- output 배열에 web_search_call 항목이 있으면 웹검색을 한 것 (searched = true)
- output 의 message → content 의 output_text 항목이 답변
  - 답변 글: text
  - 인용: annotations 중 type 이 url_citation 인 것의 url (같은 주소는 한 번만)

## 오류
- 401: 키가 틀림 / 404 또는 model not found: 모델 이름이 틀림 / 429: 너무 빠르거나 한도 도달
- 메시지에 spend_limit 또는 insufficient_quota 가 있으면 사용 한도에 도달한 것이므로 수집을 멈춘다
- 일시 오류는 기다렸다가 다시 시도한다

## 주의
- 이 수집기는 브라우저에서 API를 직접 호출하는 학습용 도구입니다. 키를 화면에서 입력하는 방식이므로 다른 사람이 쓰는 컴퓨터에서는 쓰지 않습니다.
- 키는 저장하지 않고 화면을 닫으면 사라지게 만듭니다.
- API 답변은 사람이 보는 ChatGPT 화면의 답변과 같지 않을 수 있습니다.
