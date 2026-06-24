import random
import time

def print_msg(msg):
    print(msg)
    time.sleep(0.4)

# 랭크 표시용 부호 변환
def format_stage(stage):
    return f"+{stage}" if stage >= 0 else f"{stage}"

# 능력치에 따른 랭크 보정 수치 계산 함수
def get_rank_multiplier(stage):
    if stage >= 0:
        return 1 + (stage * 0.5)
    else:
        return 2 / (2 - stage)

# 포켓몬 공식 기반 데미지 계산 함수
def calculate_damage(power, atk_stat, def_stat, atk_stage, def_stage, crit_chance, crit_multiplier, stab_bonus=1.0):
    is_crit = random.random() < crit_chance
    
    # 급소 발생 시 시전자의 불리한 랭크 다운 및 상대방의 유리한 랭크 업 무시
    eff_atk_stage = max(0, atk_stage) if is_crit else atk_stage
    eff_def_stage = min(0, def_stage) if is_crit else def_stage
    
    atk_mod = get_rank_multiplier(eff_atk_stage)
    def_mod = get_rank_multiplier(eff_def_stage)
    
    # 포켓몬스터 공식 레벨 50 데미지 계산식
    level_factor = 22
    base_damage = ((level_factor * power * (atk_stat * atk_mod)) / (50 * (def_stat * def_mod))) + 2
    
    if is_crit:
        base_damage *= crit_multiplier
        
    # 자속보정 적용 (약점 적용 안함)
    base_damage *= stab_bonus
    
    return max(1, int(base_damage)), is_crit
#레이드 시작
def start_raid():
    print("==================================================")
    print(" 🐉 브리두라스 레이드 (Ver 3.4) 🐉 ")
    print("==================================================")
    print("이상한 빛이 브리두라스를 강화합니다!")
    print("브리두라스의 체력이 3배가 됩니다. 이제 브리두라스는 더 이상 약점의 영향을 받지 않습니다!")
    print("이상한 빛의 여파로 브리두라스의 외피가 약화됩니다. 이젠 지구력이 33.3%의 확률로 발동됩니다.")
    print("시공간의 뒤틀림으로 인해 먹다낭은 음식이 상했습니다. 이제 브리두라스는 매턴 1/64만큼 회복합니다.")
    print("")
    print("바람이 당신의 포켓몬을 축복합니다.")
    print("아군 포켓몬에게 기본 회피율(5%)가 생성됩니다!")
    print("어디선가 알 수 없는 응원이 들려옵니다.")
    print("아군 포켓몬의 치명타 데미지가 증가합니다!(기본 1.5배 > 2배)")
    print("")
    print("플레이할 포켓몬을 선택하세요:")
    print("1. 파르셀 (방어를 바탕으로 안정적인 플레이가 가능한 연타형 딜러)")
    print("2. 한카리아스 (운에 의존하지만 강력한 데미지를 자랑하는 치명타 딜러)")
    # 캐릭터 선택
    while True:
        choice = input("선택 (1 또는 2): ").strip()
        if choice in ['1', '2']:
            break
        print("올바른 번호를 입력해주세요.")

    # 보스: 브리두라스 (체력 810, 약점 면역)
    boss = {
        "name": "브리두라스", "max_hp": 810, "hp": 810,
        "atk": 125, "def": 150 * 1.1, "spa": 145, "spd": 85,
        "def_stage": 0, "spa_stage": 0, "charging": False, "flinched": False
    }
    
    player = {}
    #파르셀
    if choice == '1':
        # 선택한 포켓몬 변경점 안내(패치)
        print_msg("\n[선택 완료] 파르셀을 선택하셨습니다!")
        print_msg("👉 특징: 체력 종족값 2배 상승, 열화된 속임수 주사위(연속공격시 3~5회 타격 보장)와 왕의 징표석(타격당 풀죽음 10%)을 장착, 연속 방어 가능, 급소 확률이 증가함\n")
        player = {
            "name": "파르셀", "max_hp": 207, "hp": 207,
            "atk": 147 * 1.1, "def": 200, "spd": 65,
            "atk_stage": 0, "def_stage": 0,
            "focus_energy": False, "crit_mult": 1.5, "recover_left": 3,
            "stab": 1.5
        }
    else:
        #한카리아스
        print_msg("\n[선택 완료] 한카리아스를 선택하셨습니다!")
        print_msg("👉 특징: 땅가르기의 즉사 삭제, 특성이 스나이퍼로 변경됨, 기술 배치가 본가와는 달라짐, 기술들이 일부 변경됨\n")
        player = {
            "name": "한카리아스", "max_hp": 223, "hp": 223,
            "atk": 182 * 1.1, "def": 115, "spd": 105,
            "atk_stage": 0, "def_stage": 0,
            "focus_energy": False, "crit_mult": 4.0, "recover_left": 3,
            "stab": 1.0, "digging": False
        }

    turn = 1
    boss_attack_guaranteed = False  # 구멍파기 복귀
    
    while boss["hp"] > 0 and player["hp"] > 0:
        print(f"\n{"="*20} [ {turn} 턴 ] {"="*20}")
        print(f"■ {boss['name']} HP: {int(boss['hp'])}/{boss['max_hp']} [방어: {format_stage(boss['def_stage'])} | 특공: {format_stage(boss['spa_stage'])}]")
        if boss['charging']:
            print("   ⚠️ 브리두라스가 에너지를 충전 중입니다! (다음 턴 일렉트로빔 발사)")
        print(f"■ 본인({player['name']}) HP: {int(player['hp'])}/{player['max_hp']} [공격: {format_stage(player['atk_stage'])} | 방어: {format_stage(player['def_stage'])}]")
        #기충전(치확 버프)
        if player['focus_energy']:
            print(f"   🔥 기충전 상태 (급소 확률: {100 if player['name']=='파르셀' else 50}%)")
        print(f"   💚 남은 회복 횟수: {player['recover_left']}/3")
        print("-" * 50)
        
        is_protecting = False
        boss["flinched"] = False  
        turn_executed = False
        
        # 한카리아스 구멍파기 2단계 자동 실행 로직
        if player.get('digging'):
            print_msg(f"\n⛏️ {player['name']}가 땅속에서 힘차게 튀어나와 구멍파기로 공격합니다!")
            crit_chk = 0.5 if player['focus_energy'] else 0.0417
            dmg, crit = calculate_damage(80, player['atk'], boss['def'], player['atk_stage'], boss['def_stage'], crit_chk, player['crit_mult'], 1.5)
            boss['hp'] -= dmg
            if crit:
                print_msg(f"   💥 [치명타!] 급소에 맞았다! {dmg}의 대미지!")
            else:
                print_msg(f"   🎯 {dmg}의 대미지.")
            #특성 : 지구력
            if random.random() < (1/3) and boss['def_stage'] < 6:
                boss['def_stage'] += 1
                print_msg("   🛡️ 브리두라스의 [지구력]으로 방어가 올랐다!")
                
            boss['hp'] = max(0, boss['hp'])
            player['digging'] = False
            boss_attack_guaranteed = True  # 다음 상대 공격 확정 피격 플래그 활성화
            turn_executed = True
            
            # 공격 시전 완료 시 기충전 소모
            if player['focus_energy']:
                player['focus_energy'] = False
        #레이드 클리어
        if boss["hp"] <= 0:
            print("\n==================================================")
            print(f"🎉 축하합니다! {turn}턴 만에 레이드 보스 브리두라스를 쓰러뜨렸습니다!")
            print("==================================================")
            break

        #파르셀 기배
        if not turn_executed:
            if player["name"] == "파르셀":
                while True:
                    print("1. 방어 (상대 공격 방어)")
                    print("2. 고드름침 (위력 25 명중률 100)(3~5회 연속 물리 공격) ")
                    print("3. 흑안개 (자신 포함 모든 능력치 변화 초기화)")
                    print("4. 칼춤 (공격력 +2 랭크 상승)")
                    print("5. 회복 (잃은 체력의 70% 회복)")
                    p_action = input("기술 선택 (1~5): ").strip()
                    
                    if p_action in ['1', '2', '3', '4', '5']:
                        if p_action == '5' and player['recover_left'] <= 0:
                            print_msg("\n❌ 회복 횟수를 모두 소진했습니다! 다른 기술을 선택해주세요.\n")
                            continue
                        break
                    else:
                        print_msg("\n❌ 올바르지 않은 명령입니다. 다시 선택해주세요.\n")
                #방어
                if p_action == '1':
                    is_protecting = True
                    print_msg(f"\n🛡️ {player['name']}의 방어! 공격을 막을 준비를 합니다.")
                #고드름침
                elif p_action == '2':
                    # [패치] 고드름침 타격 횟수 3~5회로 변경
                    hits = random.randint(3, 5)
                    print_msg(f"\n⚔️ {player['name']}의 고드름침! 열화된 주사위 효과로 {hits}번 공격합니다!")
                    for i in range(hits):
                        crit_chk = 1.0 if player['focus_energy'] else (1/12)
                        dmg, crit = calculate_damage(25, player['atk'], boss['def'], player['atk_stage'], boss['def_stage'], crit_chk, player['crit_mult'], player['stab'])
                        boss['hp'] -= dmg
                        if crit:
                            print(f"   💥 {i+1}타: 급소에 맞았다! {dmg}의 피해!")
                        else:
                            print(f"   🎯 {i+1}타: {dmg}의 피해!")
                        
                        if random.random() < 0.10:
                            boss["flinched"] = True
                        #지구력 1랭업
                        if random.random() < (1/3) and boss['def_stage'] < 6:
                            boss['def_stage'] += 1
                            print("   🛡️ 브리두라스의 [지구력]으로 방어가 올랐다!")
                    
                    boss['hp'] = max(0, boss['hp'])
                    
                    # 공격 시전 완료 시 기충전 상태 소모
                    if player['focus_energy']:
                        player['focus_energy'] = False
                        
                    if boss["flinched"] and boss['hp'] > 0:
                        print_msg("   👑 왕의 징표석 효과 발동! 브리두라스가 풀이 죽었습니다!")
                #랭업초기화
                elif p_action == '3':
                    print_msg(f"\n💨 {player['name']}의 흑안개! 모든 랭크 변화가 초기화됩니다.")
                    boss['def_stage'], boss['spa_stage'] = 0, 0
                    player['atk_stage'] = 0
                #칼춤
                elif p_action == '4':
                    print_msg(f"\n⚔️ {player['name']}의 칼춤! 공격력이 크게 상승합니다.")
                    player['atk_stage'] = min(6, player['atk_stage'] + 2)
                #회복약
                elif p_action == '5':
                    player['recover_left'] -= 1
                    missing_hp = player['max_hp'] - player['hp']
                    heal_amt = int(missing_hp * 0.7)
                    player['hp'] += heal_amt
                    print_msg(f"\n💚 {player['name']}의 회복! 잃은 체력의 70%인 {heal_amt}만큼 회복했습니다.")
            #한카리아스 기배     
            elif player["name"] == "한카리아스":
                while True:
                    print("1. 기충전 (다음 공격시 급소율 50% 고정)")
                    print("2. 트리플악셀 (위력 30/60/120 명중률 90)(1~3회 연속 공격, 공격마다 위력 증가)")
                    print("3. 구멍파기 (위력 80 명중률 100)(땅에 들어가 공격을 회피한 후 상대방을 공격한다.)")
                    print("4. 약화된 땅가르기 (명중률 30)(현재 체력의 절반만큼 데미지를 입힌다.)")
                    print("5. 회복 (잃은 체력의 70% 회복)")
                    p_action = input("기술 선택 (1~5): ").strip()
                    
                    if p_action in ['1', '2', '3', '4', '5']:
                        if p_action == '5' and player['recover_left'] <= 0:
                            print_msg("\n❌ 회복 횟수를 모두 소진했습니다! 다른 기술을 선택해주세요.\n")
                            continue
                        break
                    else:
                        print_msg("\n❌ 올바르지 않은 명령입니다. 다시 선택해주세요.\n")
                #기충전
                if p_action == '1':
                    print_msg(f"\n🔥 {player['name']}의 기충전! 다음 공격은 급소율이 50%로 설정됩니다.")
                    player['focus_energy'] = True
                #트악
                elif p_action == '2':
                    print_msg(f"\n⛸️ {player['name']}의 트리플악셀!")
                    rand_val = random.random() * 100
                    #일타
                    if rand_val < 72.9:
                        hits, powers = 3, [30, 60, 120]
                        print(f"   ✨ 72.9% 확률 성공! 3회 연속 공격을 개시합니다.")
                    #잃다
                    elif rand_val < 72.9 + 8.1:
                        hits, powers = 2, [30, 60]
                        print(f"   🎯 8.1% 확률 발생! 2회 연속 공격을 개시합니다.")
                    #1타    
                    elif rand_val < 72.9 + 8.1 + 9.0:
                        hits, powers = 1, [30]
                        print(f"   💥 9.0% 확률 발생! 1회 공격만 성공했습니다.")
                    #감나빗    
                    else:
                        hits, powers = 0, []
                        print(f"   💨 10.0% 확률 발생! 기술이 완전히 빗나갔습니다.")
                    #급소
                    for i in range(hits):
                        crit_chk = 0.5 if player['focus_energy'] else 0.0417
                        dmg, crit = calculate_damage(powers[i], player['atk'], boss['def'], player['atk_stage'], boss['def_stage'], crit_chk, player['crit_mult'], 1.0)
                        boss['hp'] -= dmg
                        if crit:
                            print(f"   💥 {i+1}타: [치명타!] {dmg}의 파괴적인 피해!")
                        else:
                            print(f"   🎯 {i+1}타: {dmg}의 피해.")
                        #지구력
                        if random.random() < (1/3) and boss['def_stage'] < 6:
                            boss['def_stage'] += 1
                            print("   🛡️ 브리두라스의 [지구력]으로 방어가 올랐다!")
                    boss['hp'] = max(0, boss['hp'])
                    
                    # 공격 시전 완료 시 기충전 상태 소모
                    if player['focus_energy']:
                        player['focus_energy'] = False
               #구멍파기        
                elif p_action == '3':
                    print_msg(f"\n⛏️ {player['name']}가 땅속 깊숙이 파고들어 몸을 숨겼습니다! (이번 턴 공격 완전 회피)")
                    player['digging'] = True
                #삑살구술 빗나갈 확률 == 필중    
                elif p_action == '4':
                    # [패치 적용] 약화된 땅가르기 메커니즘
                    print_msg(f"\n🌍 {player['name']}의 약화된 땅가르기!")
                    if random.random() < 0.30:  # 명중률 30%
                        dmg = int(boss['hp'] / 2)
                        boss['hp'] -= dmg
                        print_msg(f"   💥 쩍 갈라진 틈으로 브리두라스가 추락합니다! 명중에 성공하여 현재 체력의 절반({dmg})의 엄청난 피해를 입혔습니다!")
                        
                        #지구력 발동
                        if random.random() < (1/3) and boss['def_stage'] < 6:
                            boss['def_stage'] += 1
                            print_msg("   🛡️ 브리두라스의 [지구력]으로 방어가 올랐다!")
                    else:
                        print_msg("   💨 땅가르기가 빗나갔습니다!")
                    
                    # 공격 시전 완료 시 기충전 상태 소모
                    if player['focus_energy']:
                        player['focus_energy'] = False
                #회복약        
                elif p_action == '5':
                    player['recover_left'] -= 1
                    missing_hp = player['max_hp'] - player['hp']
                    heal_amt = int(missing_hp * 0.7)
                    player['hp'] += heal_amt
                    print_msg(f"\n💚 {player['name']}의 회복! 잃은 체력의 70%인 {heal_amt}만큼 회복했습니다.")
        #레이드 클리어 메세지
        if boss["hp"] <= 0:
            print("\n==================================================")
            print(f"🎉 축하합니다! {turn}턴 만에 레이드 보스 브리두라스를 쓰러뜨렸습니다!")
            print("==================================================")
            break

        # 보스 행동
        print_msg(f"\n🤖 {boss['name']}의 행동 턴입니다.")
        #풀죽음
        if boss["flinched"]:
            print_msg(f"💤 {boss['name']}가 풀이 죽어 아무것도 하지 못했습니다!")
            boss['charging'] = False  
        #일렉트로빔
        else:
            if boss['charging']:
                boss['charging'] = False
                
                has_hit = False
                if is_protecting:
                    print_msg(f"🛡️ {player['name']}이(가) 방어로 기술을 막았습니다!")
                elif player.get('digging'):
                    print_msg(f"💨 {player['name']}가 땅속에 숨어있어 브리두라스의 공격이 빗나갔습니다!")
                elif boss_attack_guaranteed:
                    has_hit = True
                #하지만이렇게간단하게피했습니다
                else:
                    if random.random() < 0.05:
                        print_msg("🍃 바람의 축복 효과 발동! 5%의 회피율로 브리두라스의 일렉트로빔을 회피했습니다!")
                    else:
                        has_hit = True
                #일렉트로빔 피격판정       
                if has_hit:
                    dmg, _ = calculate_damage(130, boss['spa'], player['spd'], boss['spa_stage'], player['def_stage'], 0, 1.0)
                    player['hp'] = max(0, player['hp'] - dmg)
                    print_msg(f"⚡ 브리두라스의 일렉트로빔 발사! {dmg}의 특수 피해를 입었습니다.")
                    
                    if boss['spa_stage'] < 6:
                        boss['spa_stage'] += 1
                        print_msg("🔺 브리두라스의 [일렉트로빔] 효과! 특수공격력이 1랭크 상승합니다!        ")
            
            #보스 공격
            else:
                b_action = random.choice(['1', '2', '3', '4'])
                #일렉트로빔
                if b_action == '1':
                    print_msg("⚡ 브리두라스가 전기를 흡수하며 일렉트로빔 에너지를 모으기 시작합니다!")
                    boss['charging'] = True
                #용성군
                elif b_action == '2':
                    print_msg("☄️ 브리두라스의 용성군 공격!")
                    has_hit = False
                    if is_protecting:
                        print_msg(f"🛡️ {player['name']}이(가) 방어로 기술을 막았습니다!")
                    elif player.get('digging'):
                        print_msg(f"💨 {player['name']}가 땅속에 숨어있어 브리두라스의 공격이 빗나갔습니다!")
                    elif boss_attack_guaranteed:
                        has_hit = True
                    else:
                        if random.random() < 0.9:  
                            if random.random() < 0.05:  
                                print_msg("🍃 바람의 축복 효과 발동! 5%의 회피율로 브리두라스의 용성군을 피해냈습니다!")
                            else:    
                                has_hit = True
                        else:
                            print_msg("💨 용성군이 빗나갔습니다!")
                            
                    if has_hit:
                        dmg, _ = calculate_damage(130, boss['spa'], player['spd'], boss['spa_stage'], player['def_stage'], 0, 1.0)
                        player['hp'] = max(0, player['hp'] - dmg)
                        print_msg(f"💥 엄청난 운석이 떨어져 {dmg}의 피해를 입었습니다.")
                        
                        # 공격이 적중했을 때 랭크 다운                       
                        boss['spa_stage'] = max(-6, boss['spa_stage'] - 2)
                        print_msg("🔻 브리두라스의 특수공격력이 크게 하락합니다.")
                #스톤엣지  
                elif b_action == '3':
                    print_msg("🪨 브리두라스의 스톤엣지 공격!")
                    has_hit = False
                    if is_protecting:
                        print_msg(f"🛡️ {player['name']}이(가) 방어로 기술을 막았습니다!")
                    elif player.get('digging'):
                        print_msg(f"💨 {player['name']}가 땅속에 숨어있어 브리두라스의 공격이 빗나갔습니다!")
                    elif boss_attack_guaranteed:
                        has_hit = True
                    else:
                        if random.random() < 0.8:
                            if random.random() < 0.05:
                                print_msg("🍃 바람의 축복 효과 발동! 5%의 회피율로 브리두라스의 스톤엣지를 회피했습니다!")
                            else:
                                has_hit = True
                        else:
                            print_msg("💨 스톤엣지가 빗나갔습니다!")
                            
                    if has_hit:
                        dmg, _ = calculate_damage(100, boss['atk'], player['def'], 0, player['def_stage'], 0, 1.0)
                        player['hp'] = max(0, player['hp'] - dmg)
                        print_msg(f"💥 바위 기둥이 솟구치며 {dmg}의 피해를 입었습니다.")
                #아이언 헤드       
                elif b_action == '4':
                    print_msg("⚙️ 브리두라스의 아이언헤드 공격!")
                    has_hit = False
                    if is_protecting:
                        print_msg(f"🛡️ {player['name']}이(가) 방어로 기술을 흘려보냈습니다.")
                    elif player.get('digging'):
                        print_msg(f"💨 {player['name']}가 땅속에 숨어있어 브리두라스의 공격이 빗나갔습니다!")
                    elif boss_attack_guaranteed:
                        has_hit = True
                    else:
                        if random.random() < 0.05:
                            print_msg("🍃 바람의 축복 효과 발동! 5%의 회피율로 브리두라스의 아이언헤드를 회피했습니다!")
                        else:
                            has_hit = True
                            
                    if has_hit:
                        dmg, _ = calculate_damage(80, boss['atk'], player['def'], 0, player['def_stage'], 0, 1.0)
                        player['hp'] = max(0, player['hp'] - dmg)
                        print_msg(f"💥 {boss['name']}의 박치기로 인해 {dmg}의 피해를 입었습니다.")
        #전멸
        if player["hp"] <= 0:
            print("\n==================================================")
            print("💀 눈앞이 캄캄해졌다! 레이드 실패...")
            print("==================================================")
            break

        # 턴 종료 페이즈
        leftovers_heal = boss['max_hp'] // 64
        boss['hp'] = min(boss['max_hp'], boss['hp'] + leftovers_heal)
        print_msg(f"\n🍎 브리두라스가 [먹다남은음식]으로 체력을 {leftovers_heal}만큼 회복했습니다.")
        
        boss_attack_guaranteed = False  
        turn += 1
#게임 시작
start_raid()
