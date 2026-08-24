"""
برنامه شبیه‌ساز بازی ورق با کارت‌های تصادفی
کاربرد: تولید دست‌های تصادفی کارت، ارزیابی و تحلیل
"""

import random
import time
from collections import Counter, defaultdict

class Card:
    """کلاس کارت"""
    SUITS = ['♠', '♥', '♦', '♣']
    RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    RANK_VALUES = {rank: i for i, rank in enumerate(RANKS)}
    
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit
        self.value = self.RANK_VALUES[rank]
    
    def __str__(self):
        return f"{self.rank}{self.suit}"
    
    def __repr__(self):
        return self.__str__()

class Deck:
    """کلاس دسته کارت"""
    def __init__(self, include_jokers=False):
        self.cards = []
        self.include_jokers = include_jokers
        self.reset()
    
    def reset(self):
        """شروع مجدد دسته کارت"""
        self.cards = []
        for suit in Card.SUITS:
            for rank in Card.RANKS:
                self.cards.append(Card(rank, suit))
        if self.include_jokers:
            self.cards.extend(['JOKER', 'JOKER'])  # جوکرها
        self.shuffle()
    
    def shuffle(self):
        """بر هم زدن کارت‌ها"""
        random.shuffle(self.cards)
    
    def deal(self, num_cards):
        """پخش کارت"""
        if num_cards > len(self.cards):
            raise ValueError("Not enough cards in deck")
        dealt = self.cards[:num_cards]
        self.cards = self.cards[num_cards:]
        return dealt
    
    def remaining(self):
        """تعداد کارت‌های باقیمانده"""
        return len(self.cards)

class PokerHandEvaluator:
    """ارزیاب دست‌های پوکر"""
    
    @staticmethod
    def evaluate_hand(cards):
        """ارزیابی دست پوکر"""
        if len(cards) != 5:
            return "Invalid hand"
        
        # استخراج رتبه‌ها و خال‌ها
        ranks = [c.rank for c in cards]
        suits = [c.suit for c in cards]
        values = [c.value for c in cards]
        
        # مرتب‌سازی بر اساس مقدار
        sorted_values = sorted(values)
        
        # بررسی‌های مختلف
        is_flush = len(set(suits)) == 1
        
        # بررسی استریت
        is_straight = False
        if len(set(sorted_values)) == 5:
            if max(sorted_values) - min(sorted_values) == 4:
                is_straight = True
            # بررسی استریت با آس (A, 2, 3, 4, 5)
            if set(sorted_values) == {0, 1, 2, 3, 12}:
                is_straight = True
        
        # شمارش رتبه‌ها
        rank_counts = Counter(ranks)
        counts = list(rank_counts.values())
        
        # تشخیص دست‌ها
        if is_flush and is_straight:
            # بررسی استریت رویال
            if set(ranks) == {'10', 'J', 'Q', 'K', 'A'}:
                return "Royal Flush"
            return "Straight Flush"
        
        if 4 in counts:
            return "Four of a Kind"
        
        if 3 in counts and 2 in counts:
            return "Full House"
        
        if is_flush:
            return "Flush"
        
        if is_straight:
            return "Straight"
        
        if 3 in counts:
            return "Three of a Kind"
        
        if counts.count(2) == 2:
            return "Two Pair"
        
        if 2 in counts:
            return "One Pair"
        
        return "High Card"
    
    @staticmethod
    def compare_hands(hand1, hand2):
        """مقایسه دو دست پوکر"""
        rank_order = [
            "High Card", "One Pair", "Two Pair", "Three of a Kind",
            "Straight", "Flush", "Full House", "Four of a Kind",
            "Straight Flush", "Royal Flush"
        ]
        
        rank1 = PokerHandEvaluator.evaluate_hand(hand1)
        rank2 = PokerHandEvaluator.evaluate_hand(hand2)
        
        if rank_order.index(rank1) > rank_order.index(rank2):
            return 1
        elif rank_order.index(rank1) < rank_order.index(rank2):
            return -1
        else:
            return 0

class PokerSimulator:
    """شبیه‌ساز بازی پوکر"""
    
    def __init__(self, num_players=6):
        self.num_players = num_players
        self.deck = Deck()
        self.players = []
        self.community_cards = []
        self.history = []
    
    def create_players(self):
        """ایجاد بازیکنان"""
        self.players = [f"Player_{i+1}" for i in range(self.num_players)]
    
    def deal_hole_cards(self):
        """پخش کارت‌های اولیه"""
        hands = {}
        for player in self.players:
            hands[player] = self.deck.deal(2)
        return hands
    
    def deal_community_cards(self, phase):
        """پخش کارت‌های مشترک"""
        if phase == 'flop':
            self.community_cards = self.deck.deal(3)
        elif phase == 'turn':
            self.community_cards.append(self.deck.deal(1)[0])
        elif phase == 'river':
            self.community_cards.append(self.deck.deal(1)[0])
    
    def simulate_hand(self):
        """شبیه‌سازی یک دست کامل"""
        self.deck.reset()
        self.community_cards = []
        
        # پخش کارت‌های اولیه
        hole_cards = self.deal_hole_cards()
        
        # فلوپ
        self.deal_community_cards('flop')
        
        # ترن
        self.deal_community_cards('turn')
        
        # ریور
        self.deal_community_cards('river')
        
        # ارزیابی دست‌ها
        results = {}
        for player, cards in hole_cards.items():
            full_hand = cards + self.community_cards
            rank = PokerHandEvaluator.evaluate_hand(full_hand)
            results[player] = {
                'hole': cards,
                'community': self.community_cards,
                'rank': rank,
                'full_hand': full_hand
            }
        
        self.history.append(results)
        return results
    
    def run_simulation(self, num_hands=100):
        """اجرای شبیه‌سازی با تعداد دست مشخص"""
        results = defaultdict(lambda: {'wins': 0, 'hands': []})
        
        for i in range(num_hands):
            hand_result = self.simulate_hand()
            
            # پیدا کردن برنده
            best_rank = "High Card"
            winner = None
            
            for player, data in hand_result.items():
                current_rank = data['rank']
                if current_rank != "Invalid hand":
                    if PokerHandEvaluator.compare_hands(
                        data['full_hand'],
                        hand_result[winner]['full_hand'] if winner else data['full_hand']
                    ) > 0 or winner is None:
                        best_rank = current_rank
                        winner = player
            
            if winner:
                results[winner]['wins'] += 1
                results[winner]['hands'].append(hand_result[winner])
        
        return results
    
    def analyze_results(self, results, num_hands):
        """تحلیل نتایج شبیه‌سازی"""
        print("=" * 60)
        print("تحلیل نتایج شبیه‌سازی پوکر")
        print("=" * 60)
        print(f"تعداد دست‌ها: {num_hands}")
        print(f"تعداد بازیکنان: {self.num_players}")
        print()
        
        # نمایش نتایج هر بازیکن
        for player, data in sorted(results.items(), key=lambda x: x[1]['wins'], reverse=True):
            win_rate = (data['wins'] / num_hands) * 100
            print(f"{player}:")
            print(f"  تعداد برد: {data['wins']}")
            print(f"  درصد برد: {win_rate:.2f}%")
            
            # تحلیل دست‌های برنده
            if data['hands']:
                hand_ranks = [h['rank'] for h in data['hands']]
                rank_counts = Counter(hand_ranks)
                print("  توزیع دست‌های برنده:")
                for rank, count in rank_counts.most_common(3):
                    print(f"    {rank}: {count} بار")
            print()

class BlackjackSimulator:
    """شبیه‌ساز بازی بلک‌جک"""
    
    def __init__(self, num_decks=6):
        self.num_decks = num_decks
        self.deck = Deck()
        self.player_hand = []
        self.dealer_hand = []
        self.history = []
    
    def reset_deck(self):
        """شروع مجدد دسته کارت"""
        self.deck = Deck()
    
    def calculate_hand_value(self, hand):
        """محاسبه ارزش دست در بلک‌جک"""
        value = 0
        aces = 0
        
        for card in hand:
            if card.rank in ['J', 'Q', 'K']:
                value += 10
            elif card.rank == 'A':
                aces += 1
                value += 11
            else:
                value += card.value + 2  # چون اندیس از 0 شروع می‌شود
        
        while value > 21 and aces > 0:
            value -= 10
            aces -= 1
        
        return value
    
    def deal_initial(self):
        """پخش کارت‌های اولیه"""
        self.deck.reset()
        self.player_hand = self.deck.deal(2)
        self.dealer_hand = self.deck.deal(2)
    
    def player_hit(self):
        """درخواست کارت جدید برای بازیکن"""
        self.player_hand.extend(self.deck.deal(1))
        return self.calculate_hand_value(self.player_hand)
    
    def dealer_play(self):
        """بازی دلال"""
        while self.calculate_hand_value(self.dealer_hand) < 17:
            self.dealer_hand.extend(self.deck.deal(1))
        return self.calculate_hand_value(self.dealer_hand)
    
    def play_hand(self, player_strategy='basic'):
        """اجرای یک دست کامل بلک‌جک"""
        self.deal_initial()
        
        player_value = self.calculate_hand_value(self.player_hand)
        dealer_upcard = self.dealer_hand[0]
        
        # استراتژی ساده بازیکن
        if player_strategy == 'basic':
            while player_value < 17:
                player_value = self.player_hit()
                if player_value > 21:
                    return {'result': 'Bust', 'player': player_value, 'dealer': None}
        
        # بازی دلال
        dealer_value = self.dealer_play()
        
        # تعیین نتیجه
        if dealer_value > 21:
            return {'result': 'Win', 'player': player_value, 'dealer': dealer_value}
        elif player_value > 21:
            return {'result': 'Bust', 'player': player_value, 'dealer': dealer_value}
        elif player_value > dealer_value:
            return {'result': 'Win', 'player': player_value, 'dealer': dealer_value}
        elif player_value < dealer_value:
            return {'result': 'Lose', 'player': player_value, 'dealer': dealer_value}
        else:
            return {'result': 'Push', 'player': player_value, 'dealer': dealer_value}
    
    def run_simulation(self, num_hands=1000, strategy='basic'):
        """اجرای شبیه‌سازی بلک‌جک"""
        results = {'Win': 0, 'Lose': 0, 'Push': 0, 'Bust': 0}
        
        for _ in range(num_hands):
            result = self.play_hand(strategy)
            results[result['result']] += 1
            self.history.append(result)
        
        return results

# مثال استفاده
if __name__ == "__main__":
    print("=" * 60)
    print("شبیه‌ساز بازی ورق با کارت‌های تصادفی")
    print("=" * 60)
    
    # شبیه‌ساز پوکر
    poker_sim = PokerSimulator(num_players=6)
    poker_sim.create_players()
    results = poker_sim.run_simulation(num_hands=50)
    poker_sim.analyze_results(results, 50)
    
    # شبیه‌ساز بلک‌جک
    print("\n" + "=" * 60)
    print("شبیه‌ساز بلک‌جک")
    print("=" * 60)
    
    blackjack_sim = BlackjackSimulator(num_decks=6)
    bj_results = blackjack_sim.run_simulation(num_hands=1000)
    
    print("نتایج شبیه‌سازی بلک‌جک (۱۰۰۰ دست):")
    total = sum(bj_results.values())
    for result, count in bj_results.items():
        percentage = (count / total) * 100
        print(f"  {result}: {count} بار ({percentage:.2f}%)")
    
    print(f"\nمجموع: {total} دست")
    print(f"برد خالص (Win - Lose): {bj_results['Win'] - bj_results['Lose']}")
