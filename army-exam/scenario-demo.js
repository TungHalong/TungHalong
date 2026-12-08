const SCENARIO_DEMOS=[
  {
    "id": "S401",
    "type": "scenario_branch",
    "prompt": "Tình huống giả lập: rà soát số liệu báo cáo tháng.",
    "maxPoints": 10,
    "status": "demo",
    "source": "Tình huống tự biên soạn; giả lập",
    "answer": null,
    "definition": {
      "start": "start",
      "nodes": [
        {
          "id": "start",
          "prompt": "Bảng tổng hợp ghi 24 hồ sơ, bảng nguồn ghi 22. Đồng chí làm gì?",
          "terminal": false,
          "choices": [
            {
              "id": "a",
              "label": "Đối chiếu bản nguồn trước khi báo cáo.",
              "next": "verify",
              "points": 5,
              "feedback": "Đối chiếu nguồn giúp làm rõ chênh lệch."
            },
            {
              "id": "b",
              "label": "Tự sửa bảng nguồn theo số tổng hợp.",
              "next": "finish_bad",
              "points": 0,
              "feedback": "Không tự sửa nguồn khi chưa xác minh."
            }
          ]
        },
        {
          "id": "verify",
          "prompt": "Phát hiện hai bản ghi bị tính hai lần. Cần làm gì tiếp?",
          "terminal": false,
          "choices": [
            {
              "id": "a",
              "label": "Ghi nhận lỗi, sửa bản tổng hợp và lưu vết.",
              "next": "finish_good",
              "points": 5,
              "feedback": "Sửa số tổng hợp và ghi lịch sử bảo đảm truy xuất."
            },
            {
              "id": "b",
              "label": "Xóa bản gốc để tránh nhầm lẫn.",
              "next": "finish_mid",
              "points": 1,
              "feedback": "Phải giữ bản gốc để đối chiếu."
            }
          ]
        },
        {
          "id": "finish_good",
          "prompt": "Hoàn thành rà soát đúng quy trình giả định.",
          "terminal": true
        },
        {
          "id": "finish_mid",
          "prompt": "Đã phát hiện lỗi nhưng xử lý lưu hồ sơ chưa phù hợp.",
          "terminal": true
        },
        {
          "id": "finish_bad",
          "prompt": "Kết thúc: chênh lệch chưa được xác minh.",
          "terminal": true
        }
      ]
    },
    "explanation": "Chấm theo điểm các quyết định trên đường đi; kết quả tối đa 10 điểm."
  },
  {
    "id": "S402",
    "type": "scenario_branch",
    "prompt": "Tình huống giả lập: tiếp nhận bộ tài liệu đề nghị hỗ trợ hành chính.",
    "maxPoints": 10,
    "status": "demo",
    "source": "Tình huống tự biên soạn; giả lập",
    "answer": null,
    "definition": {
      "start": "start",
      "nodes": [
        {
          "id": "start",
          "prompt": "Một hồ sơ thiếu một tài liệu trong danh mục kiểm tra giả định. Chọn cách xử lý.",
          "terminal": false,
          "choices": [
            {
              "id": "a",
              "label": "Ghi rõ mục thiếu, kiểm tra hướng dẫn áp dụng.",
              "next": "review",
              "points": 4,
              "feedback": "Cần kiểm tra hướng dẫn và ghi nhận tình trạng."
            },
            {
              "id": "b",
              "label": "Tự điền nội dung thay người nộp.",
              "next": "end_bad",
              "points": 0,
              "feedback": "Không tự tạo thông tin thay người nộp."
            }
          ]
        },
        {
          "id": "review",
          "prompt": "Hướng dẫn giả định yêu cầu chuyển cán bộ phụ trách xác minh. Chọn bước tiếp theo.",
          "terminal": false,
          "choices": [
            {
              "id": "a",
              "label": "Chuyển xác minh, ghi nhận thời gian và trạng thái.",
              "next": "end_good",
              "points": 6,
              "feedback": "Thực hiện đúng yêu cầu giả định."
            },
            {
              "id": "b",
              "label": "Ghi đã giải quyết trước khi có kết quả.",
              "next": "end_mid",
              "points": 0,
              "feedback": "Không ghi hoàn thành khi chưa xác minh."
            }
          ]
        },
        {
          "id": "end_good",
          "prompt": "Hồ sơ được chuyển xác minh theo quy trình giả định.",
          "terminal": true
        },
        {
          "id": "end_mid",
          "prompt": "Trạng thái bị ghi sai.",
          "terminal": true
        },
        {
          "id": "end_bad",
          "prompt": "Hồ sơ có nguy cơ chứa thông tin tự tạo.",
          "terminal": true
        }
      ]
    },
    "explanation": "Chỉ là quy trình giả lập để đánh giá cách xử lý hành chính, không phải hướng dẫn pháp lý."
  },
  {
    "id": "S403",
    "type": "form_fill",
    "prompt": "Hoàn thiện bảng tổng hợp kiểm tra dữ liệu tuyển quân giả lập.",
    "maxPoints": 10,
    "status": "demo",
    "source": "Tình huống tự biên soạn; giả lập",
    "answer": null,
    "definition": {
      "context": "Dữ liệu tổng hợp giả lập: 80 bản ghi, 50 đã kiểm tra, 30 chưa kiểm tra. Trong 50 bản ghi đã kiểm tra, 45 hợp lệ và 5 cần đối chiếu. Không có hồ sơ cá nhân.",
      "fields": [
        {
          "id": "f1",
          "label": "Tổng số bản ghi",
          "kind": "number",
          "answer": 80,
          "weight": 2,
          "feedback": "50 + 30 = 80.",
          "tolerance": 0
        },
        {
          "id": "f2",
          "label": "Đã kiểm tra",
          "kind": "number",
          "answer": 50,
          "weight": 2,
          "feedback": "Bảng nguồn ghi 50.",
          "tolerance": 0
        },
        {
          "id": "f3",
          "label": "Chưa kiểm tra",
          "kind": "number",
          "answer": 30,
          "weight": 2,
          "feedback": "80 − 50 = 30.",
          "tolerance": 0
        },
        {
          "id": "f4",
          "label": "Tỷ lệ hợp lệ trong số đã kiểm tra (%)",
          "kind": "number",
          "answer": 90,
          "weight": 3,
          "feedback": "45 / 50 × 100 = 90%.",
          "tolerance": 0.01
        },
        {
          "id": "f5",
          "label": "Trạng thái của 5 bản ghi còn lại",
          "kind": "text",
          "answer": [
            "cần đối chiếu",
            "chờ đối chiếu"
          ],
          "weight": 1,
          "feedback": "5 bản ghi cần đối chiếu."
        }
      ]
    },
    "explanation": "Dùng bảng nguồn để điền các trường; tổng trọng số 10."
  },
  {
    "id": "S404",
    "type": "form_fill",
    "prompt": "Hoàn thiện báo cáo thống kê hành chính Dân quân tự vệ giả lập.",
    "maxPoints": 10,
    "status": "demo",
    "source": "Tình huống tự biên soạn; giả lập",
    "answer": null,
    "definition": {
      "context": "Đợt rà soát giả lập có 12 biểu mẫu nhóm A và 8 biểu mẫu nhóm B. Trong tổng số có 17 biểu mẫu hoàn tất, 3 biểu mẫu cần bổ sung. Tất cả số liệu đều hư cấu.",
      "fields": [
        {
          "id": "f1",
          "label": "Tổng biểu mẫu",
          "kind": "number",
          "answer": 20,
          "weight": 3,
          "feedback": "12 + 8 = 20.",
          "tolerance": 0
        },
        {
          "id": "f2",
          "label": "Số cần bổ sung",
          "kind": "number",
          "answer": 3,
          "weight": 2,
          "feedback": "Bảng nguồn ghi 3.",
          "tolerance": 0
        },
        {
          "id": "f3",
          "label": "Tỷ lệ hoàn tất (%)",
          "kind": "number",
          "answer": 85,
          "weight": 3,
          "feedback": "17 / 20 × 100 = 85%.",
          "tolerance": 0.01
        },
        {
          "id": "f4",
          "label": "Trạng thái báo cáo",
          "kind": "choice",
          "options": [
            {
              "id": "a",
              "label": "Hoàn tất toàn bộ"
            },
            {
              "id": "b",
              "label": "Còn nội dung cần bổ sung"
            }
          ],
          "answer": "b",
          "weight": 2,
          "feedback": "Còn 3 biểu mẫu chưa hoàn tất."
        }
      ]
    },
    "explanation": "Chấm độc lập theo từng trường và trọng số."
  },
  {
    "id": "S405",
    "type": "dossier_audit",
    "prompt": "Rà soát bảng hồ sơ hành chính giả lập.",
    "maxPoints": 10,
    "status": "demo",
    "source": "Tình huống tự biên soạn; giả lập",
    "answer": null,
    "definition": {
      "context": "Quy tắc bài thi: số ngày phải hợp lệ; tổng phải bằng các thành phần; hồ sơ thiếu căn cứ thì cần xác minh, không tự kết luận. Không sử dụng quy định pháp luật cụ thể.",
      "rows": [
        {
          "id": "r1",
          "label": "Ngày ghi: 31/11/2026",
          "answer": "error",
          "weight": 3,
          "feedback": "Tháng 11 có 30 ngày."
        },
        {
          "id": "r2",
          "label": "Tổng biểu mẫu: 4 + 6 = 10",
          "answer": "ok",
          "weight": 2,
          "feedback": "Phép cộng đúng."
        },
        {
          "id": "r3",
          "label": "Căn cứ xử lý: chưa cung cấp tài liệu",
          "answer": "verify",
          "weight": 3,
          "feedback": "Thiếu căn cứ để kết luận."
        },
        {
          "id": "r4",
          "label": "Số bản: 7 + 2 = 12",
          "answer": "error",
          "weight": 2,
          "feedback": "7 + 2 = 9."
        }
      ]
    },
    "explanation": "Chấm theo từng dòng: phù hợp, có sai sót hoặc cần xác minh."
  },
  {
    "id": "S406",
    "type": "dossier_audit",
    "prompt": "Kiểm tra tính nhất quán của một bộ hồ sơ chính sách giả lập.",
    "maxPoints": 10,
    "status": "demo",
    "source": "Tình huống tự biên soạn; giả lập",
    "answer": null,
    "definition": {
      "context": "Trong tình huống này, bảng kê ghi 15 hồ sơ, gồm 11 hoàn tất và 4 đang kiểm tra. Thông tin nào thiếu nguồn thì đánh dấu cần xác minh. Đây không phải bộ hồ sơ chính sách thật.",
      "rows": [
        {
          "id": "r1",
          "label": "Báo cáo tổng hợp: 15 = 11 + 4",
          "answer": "ok",
          "weight": 2,
          "feedback": "Số liệu thống nhất."
        },
        {
          "id": "r2",
          "label": "Báo cáo ghi 14 hồ sơ hoàn tất",
          "answer": "error",
          "weight": 3,
          "feedback": "Bảng kê ghi 11 hồ sơ hoàn tất."
        },
        {
          "id": "r3",
          "label": "Thông tin về điều kiện hưởng hỗ trợ chưa có văn bản đối chiếu",
          "answer": "verify",
          "weight": 3,
          "feedback": "Không đủ căn cứ xác định điều kiện."
        },
        {
          "id": "r4",
          "label": "Ghi 4 hồ sơ đang kiểm tra",
          "answer": "ok",
          "weight": 2,
          "feedback": "Phù hợp bảng kê giả lập."
        }
      ]
    },
    "explanation": "Đánh giá khả năng đối chiếu số liệu và nhận biết thông tin cần xác minh."
  }
];
if(typeof module!=="undefined"&&module.exports)module.exports=SCENARIO_DEMOS;
if(typeof window!=="undefined")window.SCENARIO_DEMOS=SCENARIO_DEMOS;
