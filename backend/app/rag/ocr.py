import numpy as np
from paddleocr import PaddleOCR

_ocr = None  # 模型只加载一次


def get_ocr() -> PaddleOCR:
    global _ocr
    if _ocr is None:
        _ocr = PaddleOCR(
            lang="ch",
            ocr_version="PP-OCRv5",
             text_detection_model_name="PP-OCRv5_mobile_det",   # 轻量检测模型
    text_recognition_model_name="PP-OCRv5_mobile_rec", # 轻量
             enable_mkldnn=False,       
            use_doc_orientation_classify=False,  # demo 关闭方向矫正，提速
            use_doc_unwarping=False,
            use_textline_orientation=False,
        )
    return _ocr


def ocr_image(img: np.ndarray) -> str:
    """img 为 BGR 格式的 numpy 数组，返回整页识别文本。"""
    results = get_ocr().predict(img)
    lines = []
    for res in results:
        for text, score in zip(res["rec_texts"], res["rec_scores"]):
            if score >= 0.5 and text.strip():  # 低置信度的结果直接丢弃
                lines.append(text.strip())
    return "\n".join(lines)