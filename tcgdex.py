from tcgdexsdk import TCGdex, Query
from tcgdexsdk.enums import Quality, Extension
import imagehash
from PIL import Image
import time

class TCGdexMatcher:
    def __init__(self, language="en", target_set=None):
        self.tcgdex = TCGdex(language)
        self.target_set = target_set
        
        # Cache for search results to speed up repeated queries
        self.search_cache = {}
        
        # Cache for image hashes to avoid redundant downloads
        self.image_hash_cache = {}
        
        print(f"Initialized TCGdexMatcher with language={language} and target_set={target_set}")
        
        if target_set:
            try:
                set_data = self.tcgdex.set.getSync(target_set)
                print(f"Target set: {set_data.name} ({target_set})")
            except:
                print(f"Set '{target_set}' not found")
                self.target_set = None
                
    def build_card_id(self, set_id, card_number):
        """Card needs padding for id search"""
        try:
            set_data = self.tcgdex.set.getSync(set_id)
            total_cards = len(set_data.cards)
            
            if total_cards >100:
                padding = 3
            elif total_cards > 10:
                padding = 2
            else:
                padding = 1
                            
            if isinstance(card_number, str):
                card_number = int(card_number)
                
            return f"{set_id}-{str(card_number).zfill(padding)}"
                
        except:
            return f"{set_id}-{int(card_number):03d}"
            
    def search_card(self, card_name, use_cache=True):
        """Search for card by name, return best match or None"""
        
        cache_key = f"{card_name}_{self.target_set}"
        
        if use_cache and cache_key in self.search_cache:
            return self.search_cache[cache_key]
        
        query = Query().equal("name", card_name)
        
        if self.target_set:
            query = query.equal("set.id", self.target_set)
            
        try:
            cards = self.tcgdex.card.listSync(query)
            
            self.search_cache[cache_key] = cards
            
            return cards
        
        except Exception as e:
            print(f"Error searching for card '{card_name}': {e}")
            return None
        
    def get_card_image(self, card, use_cache=True):
        card_id = card.id
        
        if use_cache and card_id in self.image_hash_cache:
            return self.image_hash_cache[card_id]
        
        try:
            img = card.get_image_url(quality=Quality.HIGH, extension=Extension.PNG)
            
            self.image_hash_cache[card_id] = img
            return img
        
        except Exception as e:
            print(f"Error getting image for card '{card_id}': {e}")
            return None
        
    def find_best_match(self, card_name, query_image):
        potential_matches = self.search_card(card_name)
        
        if not potential_matches:
            return None

        query_hash = imagehash.average_hash(query_image)
        
        best_match = None
        best_score = float('inf')
        
        for card in potential_matches:
            try:
                ref_image = self.get_card_image(card)
                
                if ref_image:
                    ref_hash = imagehash.average_hash(ref_image)
                    score = query_hash - ref_hash
                    
                    if score < best_score:
                        best_score = score
                        best_match = card
                        
            except Exception as e:
                continue
            
        return best_match
    
if __name__ == "__main__":
    api = TCGdexMatcher(target_set="sv03.5")
    
    cards = api.search_card("Squirtle")
    print(f"Found {len(cards)} Squirtle cards")
    
    if cards:
        img = api.get_card_image(cards[0])
        print(img)