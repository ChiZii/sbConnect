from supabase import create_client, Client
from datetime import datetime
import urlkey
from datetime import datetime
urlkey.url
urlkey.key

# Supabase 프로젝트의 URL과 API 키 입력
url: str = urlkey.url
key: str = urlkey.key

supabase: Client = create_client(url, key)

auth_response = supabase.auth.sign_in_with_password({
    "email": urlkey.email,
    "password": urlkey.password
})

# print(auth_response.user.id)

# create table public.anyDBase (
#     id bigint generated always as identity primary key,   
#     team_id bigint not null,                              
#     inserted_at timestamp default now(),                  
#     updated_at timestamp default now(),                   
#     subject text not null,                                
#     type text not null,                                   
#     data json                                             
# );


# === Supabase DB 함수 정의 ===
def insert_anydbase(supabase, data: dict):
    """anydbase 테이블에 데이터 삽입 (inserted_at에 현재 시간 추가)"""
    data = dict(data)  # 원본 변형 방지
    data['inserted_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    response = supabase.table("anydbase").insert(data).execute()
    return response.data


def select_anydbase(supabase, filters: dict = None):
    """anydbase 테이블 전체 또는 조건부 조회"""
    query = supabase.table("anydbase").select("*")
    if filters:
        for k, v in filters.items():
            query = query.eq(k, v)
    response = query.execute()
    return response.data

# === 지정 컬럼의 중복 없는 값 리스트 (알파벳 순 정렬) ===
def select_unique_column_values(supabase, column_name: str):
    """anydbase 테이블에서 지정한 컬럼의 중복 없는 값 리스트(많이 등장한 순) 반환. 컬럼명이 없으면 빈 리스트 반환."""
    from collections import Counter
    # 유효한 컬럼명 목록 (테이블 구조에 맞게 수정)
    valid_columns = {"subject", "type", "team_id", "inserted_at", "updated_at", "data", "id"}
    if column_name not in valid_columns:
        return []
    response = supabase.table("anydbase").select(column_name).execute()
    if not response.data:
        return []
    values = [row[column_name] for row in response.data if column_name in row]
    counter = Counter(values)
    # 빈도수 내림차순, 값이 같으면 알파벳순
    return [item for item, _ in sorted(counter.items(), key=lambda x: (-x[1], str(x[0])))]

# === subject, type 값과 개수로 최근 자료 반환 함수 ===
def select_recent_by_subject_type(supabase, subject: str, type_: str, count: int):
    """
    subject, type 값과 개수를 받아 inserted_at 기준 최근 자료를 count만큼 반환.
    subject/type가 'All'이면 해당 조건을 무시하고 전체 검색.
    """
    query = supabase.table("anydbase").select("*").order("inserted_at", desc=True)
    # subject와 type_ 각각 'All'일 때만 조건을 무시
    if subject != 'All' and type_ != 'All':
        query = query.eq("subject", subject).eq("type", type_)
    elif subject != 'All' and type_ == 'All':
        query = query.eq("subject", subject)
    elif subject == 'All' and type_ != 'All':
        query = query.eq("type", type_)
    # 둘 다 'All'이면 조건 없음
    response = query.limit(count).execute()
    data = response.data
    # count가 10보다 크면 X-10 ~ X만 반환
    if isinstance(count, int) and count > 10:
        return data[count-10:count]
    return data


def update_anydbase(supabase, update_data: dict, filters: dict):
    """anydbase 테이블 조건부 수정"""
    query = supabase.table("anydbase").update(update_data)
    for k, v in filters.items():
        query = query.eq(k, v)
    response = query.execute()
    return response.data

def delete_anydbase(supabase, filters: dict):
    """anydbase 테이블 조건부 삭제"""
    query = supabase.table("anydbase").delete()
    for k, v in filters.items():
        query = query.eq(k, v)
    response = query.execute()
    return response.data

# === Supabase Storage 파일 리스트 함수 ===
def list_connectstorage_files(supabase, bucket_name="connectStorage"):
    """connectStorage 버킷의 파일 리스트 반환"""
    response = supabase.storage.from_(bucket_name).list()
    return response

# === 함수 사용 예시 ===
if __name__ == "__main__":
    print("=== INSERT ===")
    insert_data = {
        "team_id": 1002,
        "subject": "update plan",
        "type": "document",
        "data": {"deadline": "2026-02-01", "owner": "plz"}
    }
    print(insert_anydbase(supabase, insert_data))

    print("\n=== SELECT ===")
    print(select_anydbase(supabase))

    print("\n=== SELECT 조건부 ===")
    print(select_anydbase(supabase, {"team_id": 1001}))

    print("\n=== UPDATE ===")
    update_data = {
        "subject": "프로젝트 계획 수정본",
        "data": {"deadline": "2026-02-15", "owner": "zin", "status": "in-progress"}
    }
    print(update_anydbase(supabase, update_data, {"team_id": 1001}))

    print("\n=== DELETE ===")
    print(delete_anydbase(supabase, {"team_id": 1002}))

    