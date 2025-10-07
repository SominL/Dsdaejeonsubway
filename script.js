// 질문지 데이터 구조
const questions = [
    {
        id: 'q0',
        title: '대전 방문 목적을 선택해주세요:',
        type: 'travel_type',
        options: [
            '다른 지역 가는 길에 대전에서 잠깐 들러보고 싶어요 (경유형)',
            '대전을 제대로 여행하고 싶어요 (일반형)'
        ]
    },
    {
        id: 'q1_transit',
        title: '경유/환승하는 지역이 어디인가요?',
        type: 'transit_district',
        options: [
            '중구 (대전역 중심)',
            '서구 (서대전역 중심)', 
            '유성구 (유성시외버스터미널 중심)',
            '동구 (대전복합터미널 중심)',
            '대덕구 (신탄진역 중심)'
        ],
        condition: (answers) => answers.travel_type === '1'
    },
    {
        id: 'q1_transit_time',
        title: '대전에서 머무는 시간은 얼마나 되시나요?',
        type: 'available_time_hours',
        options: ['1시간', '2시간', '3시간', '4시간', '5시간'],
        condition: (answers) => answers.travel_type === '1'
    },
    {
        id: 'q1_regular',
        title: '대전에서 보낼 시간은?',
        type: 'travel_duration',
        options: ['당일치기', '1박2일', '2박3일', '3박4일'],
        condition: (answers) => answers.travel_type === '2'
    },
    {
        id: 'q3',
        title: '대전 여행을 준비하며 가장 먼저 검색한 것은?',
        type: 'search_preference',
        options: [
            '대전 맛집 추천 - 유명한 맛집부터 로컬 음식점까지',
            '대전 쇼핑몰 - 백화점, 쇼핑센터 등 쇼핑 정보',
            '대전 관광지 - 공원, 박물관 등 명소 탐색'
        ]
    },
    {
        id: 'q4',
        title: '대전에 도착한 순간, 가장 먼저 향하는 곳은?',
        type: 'first_destination',
        options: [
            '유명한 맛집 - 일단 소문난 그곳부터!',
            '지하상가나 쇼핑몰 - 필요한 것들 먼저 사볼까?',
            '관광명소나 공원 - 여행 온 김에 이 도시만의 매력을 느껴보자'
        ]
    },
    {
        id: 'q5',
        title: '대전에서 이동할 때 당신의 스타일은?',
        type: 'transport_style',
        options: [
            '걸어서 동네 곳곳 누비기 - 발품이 최고지!',
            '지하철·버스로 효율적으로 - 대중교통이 편해!',
            '택시·자가용으로 편안하게 - 시간이 아까워!'
        ]
    },
    {
        id: 'q6',
        title: '여행에서 당신의 전반적인 스타일은?',
        type: 'travel_pace',
        options: [
            '많은 곳을 빠르게 둘러보기 - 이것저것 다 해봐야지!',
            '적당한 속도로 여행하기 - 계획한 대로 차근차근',
            '적은 곳을 깊이 있게 즐기기 - 하나하나 제대로 만끽하자'
        ]
    },
    {
        id: 'q7',
        title: '맛있는 점심 후 1시간 정도 시간이 남았어요',
        type: 'after_lunch',
        options: [
            '근처 디저트 카페 탐방 - 후식은 별미지!',
            '주변 상점가 구경하기 - 이것저것 구경해볼까?',
            '인근 공원이나 거리 산책 - 소화도 시킬 겸 걸어보자'
        ]
    },
    {
        id: 'q8',
        title: '어? 생각보다 많이 나왔네요. 그래도 OK라면?',
        type: 'spending_attitude',
        options: [
            '진짜 맛있는 대전 음식이었으니까!',
            '꼭 갖고 싶던 물건을 샀으니까!',
            '평생 기억에 남을 특별한 체험이었으니까!'
        ]
    },
    {
        id: 'q9',
        title: '대전 거리를 걸으며 가장 즐거운 순간은?',
        type: 'walking_pleasure',
        options: [
            '골목에서 발견한 숨은 맛집 - 이런 곳이 진짜 맛집이지!',
            '예쁜 소품샵이나 로컬 브랜드 발견 - 이런 건 여기서만 살 수 있어',
            '대전만의 독특한 풍경과 분위기 - 이 도시의 매력을 발견했어'
        ]
    },
    {
        id: 'q10',
        title: '또 대전에 온다면 그 이유는?',
        type: 'return_reason',
        options: [
            '아직 못 가본 맛집들이 너무 많아서',
            '새로운 팝업이나 신상 상품 때문에',
            '아직 가보지 못한 숨은 명소들을 발견하고 싶어서'
        ]
    }
];

// 앱 상태 관리
class TravelRecommendationApp {
    constructor() {
        this.currentQuestionIndex = 0;
        this.answers = {};
        this.filteredQuestions = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.filterQuestions();
        this.showLoadingScreen();
    }

    setupEventListeners() {
        document.getElementById('start-btn').addEventListener('click', () => {
            this.showQuestionScreen();
        });

        document.getElementById('next-btn').addEventListener('click', () => {
            this.nextQuestion();
        });

        document.getElementById('prev-btn').addEventListener('click', () => {
            this.prevQuestion();
        });

        document.getElementById('restart-btn').addEventListener('click', () => {
            this.restart();
        });

        document.getElementById('share-btn').addEventListener('click', () => {
            this.shareResults();
        });
    }

    showLoadingScreen() {
        setTimeout(() => {
            document.getElementById('loading-screen').style.display = 'none';
            document.getElementById('app').style.display = 'block';
        }, 2000);
    }

    filterQuestions() {
        this.filteredQuestions = questions.filter(question => {
            if (!question.condition) return true;
            return question.condition(this.answers);
        });
    }

    showQuestionScreen() {
        document.getElementById('start-screen').style.display = 'none';
        document.getElementById('question-screen').style.display = 'flex';
        this.currentQuestionIndex = 0;
        this.showCurrentQuestion();
    }

    showCurrentQuestion() {
        const question = this.filteredQuestions[this.currentQuestionIndex];
        if (!question) {
            this.showResults();
            return;
        }

        // 질문 제목 업데이트
        document.getElementById('question-title').textContent = question.title;

        // 진행률 업데이트
        const progress = ((this.currentQuestionIndex + 1) / this.filteredQuestions.length) * 100;
        document.getElementById('progress').style.width = `${progress}%`;
        document.getElementById('current-q').textContent = this.currentQuestionIndex + 1;
        document.getElementById('total-q').textContent = this.filteredQuestions.length;

        // 옵션 생성
        this.renderOptions(question);

        // 네비게이션 버튼 상태 업데이트
        this.updateNavigationButtons();
    }

    renderOptions(question) {
        const container = document.getElementById('options-container');
        container.innerHTML = '';

        question.options.forEach((option, index) => {
            const optionElement = document.createElement('div');
            optionElement.className = 'option';
            optionElement.innerHTML = `<div class="option-text">${option}</div>`;

            // 이미 선택된 답변이 있으면 하이라이트
            const answerKey = question.type;
            if (this.answers[answerKey] === String(index + 1)) {
                optionElement.classList.add('selected');
            }

            optionElement.addEventListener('click', () => {
                this.selectOption(question, index + 1, optionElement);
            });

            container.appendChild(optionElement);
        });
    }

    selectOption(question, value, optionElement) {
        // 이전 선택 해제
        document.querySelectorAll('.option').forEach(opt => {
            opt.classList.remove('selected');
        });

        // 새 선택 하이라이트
        optionElement.classList.add('selected');

        // 답변 저장
        this.answers[question.type] = String(value);

        // 다음 버튼 활성화
        document.getElementById('next-btn').disabled = false;

        // 조건부 질문 필터링 업데이트
        this.filterQuestions();
    }

    updateNavigationButtons() {
        const prevBtn = document.getElementById('prev-btn');
        const nextBtn = document.getElementById('next-btn');

        // 이전 버튼
        prevBtn.style.display = this.currentQuestionIndex > 0 ? 'block' : 'none';

        // 다음 버튼
        const currentQuestion = this.filteredQuestions[this.currentQuestionIndex];
        const hasAnswer = currentQuestion && this.answers[currentQuestion.type];
        nextBtn.disabled = !hasAnswer;
        
        if (this.currentQuestionIndex === this.filteredQuestions.length - 1) {
            nextBtn.textContent = '결과 보기';
        } else {
            nextBtn.textContent = '다음';
        }
    }

    nextQuestion() {
        if (this.currentQuestionIndex < this.filteredQuestions.length - 1) {
            this.currentQuestionIndex++;
            this.showCurrentQuestion();
        } else {
            this.showResults();
        }
    }

    prevQuestion() {
        if (this.currentQuestionIndex > 0) {
            this.currentQuestionIndex--;
            this.showCurrentQuestion();
        }
    }

    async showResults() {
        document.getElementById('question-screen').style.display = 'none';
        document.getElementById('result-screen').style.display = 'flex';
        
        const userProfile = this.generateUserProfile();
        
        // 로딩 표시
        document.getElementById('result-content').innerHTML = `
            <div style="text-align: center; padding: 40px;">
                <div class="loading-spinner"></div>
                <p style="margin-top: 20px; color: #666;">맞춤 여행 코스를 생성하고 있습니다...</p>
            </div>
        `;
        
        try {
            // API 호출하여 실제 추천 결과 받기
            const response = await fetch('/api/recommend', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    user_profile: userProfile
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.displayResults(userProfile, data.recommendation);
            } else {
                throw new Error(data.error || '추천 생성에 실패했습니다.');
            }
        } catch (error) {
            console.error('API 호출 오류:', error);
            this.displayResults(userProfile, null, error.message);
        }
    }

    generateUserProfile() {
        console.log('사용자 답변:', this.answers);  // 디버그 로그
        
        const profile = {
            travel_type: this.answers.travel_type === '1' ? 'transit' : 'regular',
            persona_percentages: this.calculatePersonaPercentages()
        };

        if (profile.travel_type === 'transit') {
            if (this.answers.transit_district) {
                profile.transit_district = ['중구', '서구', '유성구', '동구', '대덕구'][parseInt(this.answers.transit_district) - 1];
            }
            if (this.answers.available_time_hours) {
                profile.available_time_hours = parseInt(this.answers.available_time_hours);
            }
        } else {
            if (this.answers.travel_duration) {
                const durations = ['당일치기', '1박2일', '2박3일', '3박4일'];
                profile.travel_duration = durations[parseInt(this.answers.travel_duration) - 1];
            }
        }

        // 교통 수단 및 페이스 설정
        const transportTypes = {'1': '도보형', '2': '대중교통형', '3': '자가용형'};
        const paceTypes = {'1': '빠른형', '2': '기본형', '3': '여유형'};
        
        if (this.answers.transport_style) {
            profile.transport_style = transportTypes[this.answers.transport_style];
        }
        if (this.answers.travel_pace) {
            profile.travel_pace = paceTypes[this.answers.travel_pace];
        }

        console.log('생성된 프로필:', profile);  // 디버그 로그
        return profile;
    }

    calculatePersonaPercentages() {
        // 페르소나 비율 계산 (Q3, Q4, Q7-Q10 총 6개)
        const personaAnswers = [
            this.answers.search_preference,
            this.answers.first_destination,
            this.answers.after_lunch,
            this.answers.spending_attitude,
            this.answers.walking_pleasure,
            this.answers.return_reason
        ];

        const personaCounts = {'1': 0, '2': 0, '3': 0};
        personaAnswers.forEach(answer => {
            if (answer) personaCounts[answer]++;
        });

        const totalQuestions = personaAnswers.length;
        const percentages = {};

        if (this.answers.travel_type === '1') {
            // 경유형: 기본 25% + 나머지 75%를 Q3-Q10 답변 비율로 분배
            percentages['경유형'] = 25;
            percentages['맛집형'] = (personaCounts['1'] / totalQuestions) * 75;
            percentages['쇼핑형'] = (personaCounts['2'] / totalQuestions) * 75;
            percentages['관광형'] = (personaCounts['3'] / totalQuestions) * 75;
        } else {
            // 일반형: Q3-Q10 답변 비율로만 계산
            percentages['경유형'] = 0;
            percentages['맛집형'] = (personaCounts['1'] / totalQuestions) * 100;
            percentages['쇼핑형'] = (personaCounts['2'] / totalQuestions) * 100;
            percentages['관광형'] = (personaCounts['3'] / totalQuestions) * 100;
        }

        return percentages;
    }

    displayResults(userProfile, recommendation = null, error = null) {
        const resultContent = document.getElementById('result-content');
        
        let html = `
            <div class="result-section">
                <h3>🎭 당신의 여행 스타일</h3>
                <p><strong>여행 유형:</strong> ${userProfile.travel_type === 'transit' ? '경유형' : '일반형'}</p>
        `;

        if (userProfile.travel_type === 'transit') {
            html += `
                <p><strong>중심 지역:</strong> ${userProfile.transit_district}</p>
                <p><strong>이용 가능 시간:</strong> ${userProfile.available_time_hours}시간</p>
            `;
        } else {
            html += `<p><strong>여행 기간:</strong> ${userProfile.travel_duration}</p>`;
        }

        html += `
                <p><strong>교통 수단:</strong> ${userProfile.transport_style}</p>
                <p><strong>여행 페이스:</strong> ${userProfile.travel_pace}</p>
            </div>

            <div class="result-section">
                <h3>🎨 페르소나 분석</h3>
        `;

        Object.entries(userProfile.persona_percentages).forEach(([persona, percentage]) => {
            if (percentage > 0) {
                html += `<p><strong>${persona}:</strong> ${percentage.toFixed(1)}%</p>`;
            }
        });

        html += `</div>`;

        // 오류 처리
        if (error) {
            html += `
                <div class="result-section" style="border-left-color: #ff6b6b;">
                    <h3>❌ 오류 발생</h3>
                    <p>${error}</p>
                    <p>잠시 후 다시 시도해주세요.</p>
                </div>
            `;
        } else if (recommendation) {
            // 실제 추천 결과 표시
            html += this.renderRecommendation(recommendation, userProfile);
        } else {
            // 기본 메시지
            html += `
                <div class="result-section">
                    <h3>📍 추천 동선</h3>
                    <p>추천 결과를 준비 중입니다...</p>
                </div>
            `;
        }

        resultContent.innerHTML = html;
    }

    renderRecommendation(recommendation, userProfile) {
        let html = '';

        if (recommendation.type && recommendation.type.includes('경유형')) {
            // 경유형 결과
            html += `
                <div class="result-section">
                    <h3>📍 경유형 맞춤 동선</h3>
                    <p><strong>중심 지역:</strong> ${recommendation.transit_district} (${recommendation.hub_info.name})</p>
                    <p><strong>총 소요시간:</strong> ${recommendation.total_time}분 (${Math.floor(recommendation.total_time/60)}시간 ${recommendation.total_time%60}분)</p>
            `;

            if (recommendation.route && recommendation.route.length > 0) {
                recommendation.route.forEach((stop, index) => {
                    const poi = stop.poi;
                    html += this.renderRouteItem(poi, stop, index, userProfile);
                });
            } else {
                html += `<p>추천할 수 있는 장소를 찾을 수 없습니다.</p>`;
            }

            html += `</div>`;
        } else {
            // 일반형 결과
            html += `
                <div class="result-section">
                    <h3>📍 ${recommendation.type || '맞춤 동선'}</h3>
            `;

            if (recommendation.routes) {
                Object.entries(recommendation.routes).forEach(([routeName, routeInfo]) => {
                    html += `<h4>${routeName}</h4>`;
                    
                    if (routeInfo.error) {
                        html += `<p style="color: #ff6b6b;">${routeInfo.error}</p>`;
                    } else if (routeInfo.itinerary) {
                        Object.entries(routeInfo.itinerary).forEach(([day, dailyRoute]) => {
                            html += `<h5>${day} (${Math.floor(dailyRoute.total_time/60)}시간 ${dailyRoute.total_time%60}분)</h5>`;
                            
                            if (dailyRoute.route && dailyRoute.route.length > 0) {
                                dailyRoute.route.forEach((stop, index) => {
                                    const poi = stop.poi;
                                    html += this.renderRouteItem(poi, stop, index, userProfile, true);
                                });
                            }
                        });
                    }
                });
            }

            html += `</div>`;
        }

        // 맞춤 추천 이유
        html += `
            <div class="result-section">
                <h3>💡 맞춤 추천 이유</h3>
                <p>• 당신의 ${userProfile.travel_pace} 스타일에 맞춰 체류시간을 조정했습니다</p>
                <p>• ${userProfile.transport_style}를 고려한 효율적인 이동 경로를 제안했습니다</p>
                <p>• 페르소나 분석 결과를 바탕으로 맞춤형 장소를 선별했습니다</p>
                <p>• 실제 대전 여행객 데이터를 분석한 전이확률을 적용했습니다</p>
            </div>
        `;

        return html;
    }

    renderRouteItem(poi, stop, index, userProfile, isIndented = false) {
        const indentClass = isIndented ? 'route-item-indented' : '';
        const indentStyle = isIndented ? 'margin-left: 20px;' : '';
        
        let html = `<div class="route-item ${indentClass}" style="${indentStyle}">`;
        
        // 장소명과 카테고리
        const categoryNames = {
            'CE7': '카페',
            'FD6': '음식점',
            'SP7': '쇼핑',
            'CT1': '문화시설',
            'AT4': '관광명소',
            'AD5': '숙박시설'
        };
        
        const categoryName = categoryNames[poi.category_group_code] || '기타';
        
        html += `<div class="place-name">${poi.name || 'Unknown'}</div>`;
        html += `<div class="category">${categoryName}</div>`;
        
        // 시간 정보
        if (stop.relative_time && index > 0) {
            const travelTime = stop.travel_time || 0;
            const stayTime = stop.stay_duration || 0;
            
            let transportMethod = "도보";
            if (travelTime > 10) {
                if (userProfile.transport_style === "대중교통형") {
                    transportMethod = "대중교통";
                } else if (userProfile.transport_style === "자가용형") {
                    transportMethod = "차량";
                }
            }
            
            if (stop.type === "accommodation") {
                html += `<div class="time-info">+${travelTime}분 이동(${transportMethod}) → 체크인</div>`;
            } else if (stop.type === "return_to_accommodation") {
                html += `<div class="time-info">+${travelTime}분 이동(${transportMethod}) → 숙소 복귀</div>`;
            } else {
                html += `<div class="time-info">+${travelTime}분 이동(${transportMethod}) → ${stayTime}분 체류</div>`;
            }
        } else if (index === 0) {
            const stayTime = stop.stay_duration || 0;
            if (stop.type === "accommodation_start") {
                html += `<div class="time-info">숙소 출발점</div>`;
            } else {
                html += `<div class="time-info">시작점 → ${stayTime}분 체류 예상</div>`;
            }
        }
        
        // 평점 정보
        const rating = poi.naver_rating;
        if (rating && rating > 0) {
            html += `<div class="rating">⭐ 평점: ${rating.toFixed(1)}/5.0</div>`;
        }
        
        // 리뷰 정보
        const visitorReviews = poi.naver_review_visitor || 0;
        const blogReviews = poi.naver_review_blog || 0;
        if (visitorReviews > 0 || blogReviews > 0) {
            let reviewInfo = [];
            if (visitorReviews > 0) {
                reviewInfo.push(`방문자리뷰 ${Math.floor(visitorReviews)}개`);
            }
            if (blogReviews > 0) {
                reviewInfo.push(`블로그리뷰 ${Math.floor(blogReviews)}개`);
            }
            html += `<div class="rating">📝 ${reviewInfo.join(' | ')}</div>`;
        }
        
        // 주소 정보
        const address = poi.address;
        if (address) {
            const shortAddress = address.split(' ').slice(0, 2).join(' ');
            html += `<div class="address">📍 ${shortAddress}</div>`;
        }
        
        // 네이버 플레이스 URL
        const naverUrl = poi.naver_place_url;
        if (naverUrl) {
            html += `<div class="address">🔗 <a href="${naverUrl}" target="_blank" style="color: #667eea;">네이버 플레이스</a></div>`;
        }
        
        html += `</div>`;
        return html;
    }

    restart() {
        this.currentQuestionIndex = 0;
        this.answers = {};
        this.filterQuestions();
        
        document.getElementById('result-screen').style.display = 'none';
        document.getElementById('start-screen').style.display = 'flex';
    }

    shareResults() {
        if (navigator.share) {
            navigator.share({
                title: '대전 여행 맞춤 추천',
                text: '대전1호선빌런의 AI 추천 시스템으로 맞춤 여행 코스를 받아보세요!',
                url: window.location.href
            });
        } else {
            // 클립보드에 복사
            const text = '대전 여행 맞춤 추천 시스템 - 대전1호선빌런\n' + window.location.href;
            navigator.clipboard.writeText(text).then(() => {
                alert('링크가 클립보드에 복사되었습니다!');
            });
        }
    }
}

// 앱 초기화
document.addEventListener('DOMContentLoaded', () => {
    new TravelRecommendationApp();
});
