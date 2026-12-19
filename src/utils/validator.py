import os
import random
from config.settings import TWITTER_LIMITS
from src.utils.tweet_analyzer import calculate_x_char_weight

# เก็บข้อความล่าสุดที่เคยใช้ (ป้องกันซ้ำเร็วเกินไป)
_recently_used = []
MAX_RECENT = 5  # ไม่ให้ใช้ซ้ำภายใน 5 ครั้งล่าสุด

def prepare_tweet_content(msg_index, messages_list, hashtag_pool):
    """
    สุ่มเลือกข้อความจากลิสต์ทั้งหมด โดยหลีกเลี่ยงข้อความที่เพิ่งใช้ไป
    แล้วสุ่มแฮชแท็กมาต่อท้าย (จำกัดจำนวน)
    """
    global _recently_used
    
    if not messages_list:
        return ""
    
    # กรองข้อความที่ยังไม่เคยใช้ล่าสุด
    available = [m for m in messages_list if m not in _recently_used]
    
    # ถ้าใช้หมดแล้ว ให้รีเซ็ต
    if not available:
        available = messages_list[:]
        _recently_used.clear()
    
    # สุ่มเลือก
    base_msg = random.choice(available).strip() + "\n\n"
    
    # บันทึกว่าใช้แล้ว
    _recently_used.append(base_msg.strip())
    if len(_recently_used) > MAX_RECENT:
        _recently_used.pop(0)
    
    # สุ่มแฮชแท็ก (จำกัดไม่เกิน 4 ตัว เพื่อไม่ให้ดูสแปม)
    tags = list(set(hashtag_pool))
    random.shuffle(tags)
    selected_tags = tags[:4]
    
    final_msg = base_msg
    MAX_CHARS = TWITTER_LIMITS["MAX_CHARS"]
    
    for t in selected_tags:
        test_msg = final_msg + t + " "
        if calculate_x_char_weight(test_msg) <= MAX_CHARS:
            final_msg = test_msg
        else:
            break
    
    return final_msg.strip()

def filter_existing_images(image_paths):
    if not image_paths:
        return []
    return [img for img in image_paths if os.path.exists(img)]