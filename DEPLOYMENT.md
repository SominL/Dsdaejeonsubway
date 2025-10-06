# 🚀 웹 배포 가이드

대전 여행 맞춤 추천 시스템을 온라인에 배포하여 다른 사람들이 접속할 수 있도록 설정하는 방법입니다.

## 📋 배포 전 준비사항

### 1. Git 저장소 생성
```bash
# 프로젝트 폴더에서 Git 초기화
git init
git add .
git commit -m "Initial commit: 대전 여행 추천 시스템"
```

### 2. GitHub에 업로드
```bash
# GitHub에서 새 저장소 생성 후
git remote add origin https://github.com/yourusername/daejeon-travel-recommendation.git
git branch -M main
git push -u origin main
```

## 🌐 배포 옵션

### 옵션 1: Railway (추천) ⭐
**가장 간단하고 빠른 배포 방법**

1. **Railway 가입**: https://railway.app
2. **GitHub 연동**: GitHub 계정으로 로그인
3. **프로젝트 배포**:
   - "New Project" 클릭
   - "Deploy from GitHub repo" 선택
   - 저장소 선택 후 "Deploy"
4. **완료**: 자동으로 배포 URL 생성됨

**장점**: 
- 무료 플랜 제공
- 자동 HTTPS
- 간단한 설정
- 빠른 배포

---

### 옵션 2: Render
**안정적인 무료 호스팅**

1. **Render 가입**: https://render.com
2. **새 Web Service 생성**:
   - "New +" → "Web Service"
   - GitHub 저장소 연결
   - 설정:
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `python app.py`
3. **배포 완료**

**장점**:
- 무료 플랜 (월 750시간)
- 자동 배포
- 커스텀 도메인 지원

---

### 옵션 3: Heroku
**전통적인 PaaS 서비스**

1. **Heroku CLI 설치**: https://devcenter.heroku.com/articles/heroku-cli
2. **Heroku 앱 생성**:
```bash
heroku create your-app-name
```
3. **배포**:
```bash
git push heroku main
```

**장점**:
- 안정적인 서비스
- 다양한 애드온
- 확장성

**단점**:
- 무료 플랜 종료됨 (유료)

---

### 옵션 4: PythonAnywhere
**Python 전용 호스팅**

1. **가입**: https://www.pythonanywhere.com
2. **Web App 생성**:
   - "Web" 탭 → "Add a new web app"
   - "Flask" 선택
3. **파일 업로드**:
   - Files 탭에서 파일들 업로드
4. **설정 수정**:
   - WSGI 파일에서 app.py 경로 설정

---

## 🎯 추천 배포 순서

### 1순위: Railway
- 가장 빠르고 간단
- 무료 플랜 제공
- GitHub 연동으로 자동 배포

### 2순위: Render  
- 안정적인 서비스
- 무료 플랜 제공
- 자동 HTTPS

## 📝 배포 후 확인사항

### 1. API 테스트
배포된 URL + `/api/test`로 접속하여 API 동작 확인

### 2. 메인 페이지 테스트
배포된 URL로 접속하여 전체 기능 테스트

### 3. 모바일 테스트
스마트폰에서 접속하여 반응형 디자인 확인

## 🔧 문제 해결

### 일반적인 문제들

**1. 포트 오류**
```python
# app.py에서 포트 설정 확인
port = int(os.environ.get('PORT', 5000))
```

**2. 의존성 오류**
```bash
# requirements.txt 버전 확인
pip freeze > requirements.txt
```

**3. 경로 오류**
```python
# 상대 경로를 절대 경로로 변경
import os
file_path = os.path.join(os.path.dirname(__file__), 'data', 'poi_cleaned최종.csv')
```

## 📱 공유 방법

배포 완료 후 다음과 같이 공유하세요:

```
🏛️ 대전 여행 맞춤 추천 시스템
대전1호선빌런 팀이 만든 AI 기반 여행 추천 서비스

🔗 링크: https://your-app-name.railway.app

✨ 주요 기능:
• 경유형/일반형 맞춤 추천
• 페르소나 기반 동선 생성  
• 실제 POI 데이터 활용
• 모바일 최적화

#대전여행 #AI추천 #여행플래너
```

## 🚨 중요 사항

1. **POI 데이터 경로**: 배포 시 CSV 파일 경로를 절대 경로로 수정해야 할 수 있습니다.
2. **무료 플랜 제한**: 각 플랫폼의 무료 플랜 제한사항 확인
3. **도메인 설정**: 커스텀 도메인 사용 시 DNS 설정 필요

## 📞 지원

배포 중 문제가 발생하면:
1. 로그 확인 (각 플랫폼의 로그 탭)
2. 환경 변수 설정 확인
3. 의존성 버전 호환성 확인
