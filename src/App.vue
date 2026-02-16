<script setup lang="ts">
import { ref, computed } from 'vue'
import catalogData from './catalog.json'

interface Game {
  title: string;
  developer: string;
  publisher: string;
  icon?: string | null;
  url?: string;
  rating?: number | string;
  description?: string;
  screenshots?: string[];
  devices?: string[];
  size?: string;
  ageRating?: string;
  status?: 'Active' | 'Left Arcade' | string;
  genres?: string[];
}

const games = ref<Game[]>(catalogData)
const searchQuery = ref('')
const selectedGame = ref<Game | null>(null)

// Filter states
const filterAppleTV = ref(false)
const filterLocalMultiplayer = ref(false)
const filterStatus = ref<'All' | 'Active' | 'Legacy'>('Active')

const isAppleTVCompatible = (game: Game) => {
  if (!game.devices) return false
  return game.devices.some(d => d.toLowerCase().includes('appletv'))
}

const hasLocalMultiplayer = (game: Game) => {
  const text = (game.title + ' ' + (game.description || '')).toLowerCase()
  // Manual overrides for known arcade hits
  const known = ['crossy road castle', 'pac-man party royale', 'charrua soccer', 'cricket through the ages', 'lego brawls', 'songpop party', 'super mega mini party']
  if (known.includes(game.title.toLowerCase())) return true
  
  const keywords = ['local multiplayer', 'local co-op', 'same device', 'split screen', 'shared screen', 'play with friends on a single', '2-4 players']
  return keywords.some(k => text.includes(k))
}

const filteredGames = computed(() => {
  let result = games.value
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(game => 
      game.title.toLowerCase().includes(query) ||
      game.developer.toLowerCase().includes(query)
    )
  }

  if (filterStatus.value === 'Active') {
    result = result.filter(game => game.status !== 'Left Arcade')
  } else if (filterStatus.value === 'Legacy') {
    result = result.filter(game => game.status === 'Left Arcade')
  }

  if (filterAppleTV.value) {
    result = result.filter(game => isAppleTVCompatible(game))
  }

  if (filterLocalMultiplayer.value) {
    result = result.filter(game => hasLocalMultiplayer(game))
  }

  // Sort so games with icons/screenshots appear first
  return [...result].sort((a, b) => {
    const aScore = (a.icon ? 2 : 0) + (a.screenshots?.length ? 1 : 0);
    const bScore = (b.icon ? 2 : 0) + (b.screenshots?.length ? 1 : 0);
    return bScore - aScore;
  })
})

const openDetails = (game: Game) => {
  selectedGame.value = game
  document.body.style.overflow = 'hidden'
}

const closeDetails = () => {
  selectedGame.value = null
  document.body.style.overflow = 'auto'
}

const openStore = (url?: string) => {
  if (url) window.open(url, '_blank')
}
</script>

<template>
  <div class="min-h-screen bg-gray-50 w-full pb-20">
    <!-- Header -->
    <header class="bg-white border-b border-gray-200 sticky top-0 z-30 shadow-sm">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
          <div @click="searchQuery = ''; filterAppleTV = false; filterLocalMultiplayer = false" class="cursor-pointer shrink-0">
            <h1 class="text-3xl font-black text-gray-900 flex items-center gap-2">
              <span class="bg-red-600 text-white px-3 py-1 rounded-lg">Arcade</span>
              <span>Catalog</span>
            </h1>
          </div>
          
          <div class="flex flex-col sm:flex-row items-center gap-4 w-full max-w-3xl">
            <div class="relative w-full">
              <input
                v-model="searchQuery"
                type="text"
                placeholder="Search titles..."
                class="w-full pl-4 pr-10 py-3 bg-gray-100 border-transparent rounded-xl text-sm focus:bg-white focus:ring-2 focus:ring-red-500 transition-all outline-none border border-gray-200"
              />
            </div>
            
            <!-- Filter Toggles -->
            <div class="flex flex-wrap gap-2 shrink-0">
              <div class="flex bg-gray-100 p-1 rounded-xl border border-gray-200">
                <button 
                  @click="filterStatus = 'Active'"
                  :class="[filterStatus === 'Active' ? 'bg-green-600 text-white shadow-sm' : 'text-gray-500 hover:text-gray-700']"
                  class="px-3 py-2 rounded-lg text-xs font-bold transition-all"
                >
                  Active
                </button>
                <button 
                  @click="filterStatus = 'Legacy'"
                  :class="[filterStatus === 'Legacy' ? 'bg-amber-500 text-white shadow-sm' : 'text-gray-500 hover:text-gray-700']"
                  class="px-3 py-2 rounded-lg text-xs font-bold transition-all"
                >
                  Legacy
                </button>
                <button 
                  @click="filterStatus = 'All'"
                  :class="[filterStatus === 'All' ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700']"
                  class="px-3 py-2 rounded-lg text-xs font-bold transition-all"
                >
                  All
                </button>
              </div>

              <button 
                @click="filterAppleTV = !filterAppleTV"
                :class="[filterAppleTV ? 'bg-black text-white shadow-md' : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200']"
                class="px-4 py-3 rounded-xl text-xs font-bold transition-all flex items-center gap-2"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M2 6a2 2 0 012-2h12a2 2 0 012 2v7a2 2 0 01-2 2H4a2 2 0 01-2-2V6zM14.553 7.106A1 1 0 0014 8v4a1 1 0 00.553.894l2 1A1 1 0 0018 13V7a1 1 0 00-1.447-.894l-2 1z" />
                </svg>
                Apple TV
              </button>
              
              <button 
                @click="filterLocalMultiplayer = !filterLocalMultiplayer"
                :class="[filterLocalMultiplayer ? 'bg-red-600 text-white shadow-md' : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200']"
                class="px-4 py-3 rounded-xl text-xs font-bold transition-all flex items-center gap-2 text-nowrap"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M13 6a3 3 0 11-6 0 3 3 0 016 0zM18 8a2 2 0 11-4 0 2 2 0 014 0zM14 15a4 4 0 00-8 0v3h8v-3zM6 8a2 2 0 11-4 0 2 2 0 014 0zM16 18v-3a5.972 5.972 0 00-.75-2.906A3.005 3.005 0 0119 15v3h-3zM4.75 12.094A5.973 5.972 0 004 15v3H1v-3a3 3 0 013.75-2.906z" />
                </svg>
                Local Multiplayer
              </button>
            </div>
          </div>
        </div>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-10">
      <div class="flex items-center justify-between mb-8">
        <h2 class="text-lg font-bold text-gray-800 flex items-center gap-2">
          <span>Results</span> 
          <span class="px-2 py-0.5 rounded-md text-xs font-black bg-gray-200 text-gray-700">
            {{ filteredGames.length }}
          </span>
        </h2>
        <div v-if="filterAppleTV || filterLocalMultiplayer" class="text-xs text-red-600 font-bold uppercase tracking-widest">
          Active Filters
        </div>
      </div>

      <!-- Grid -->
      <div v-if="filteredGames.length > 0" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        <div
          v-for="game in filteredGames"
          :key="game.title"
          class="group bg-white rounded-2xl border border-gray-200 overflow-hidden hover:border-red-300 hover:shadow-xl transition-all duration-300 flex flex-col cursor-pointer"
          @click="openDetails(game)"
        >
          <div class="p-5 flex-grow">
            <div class="w-16 h-16 rounded-2xl mb-4 overflow-hidden bg-gray-100 flex items-center justify-center shadow-inner group-hover:scale-105 transition-transform duration-300 relative">
              <img v-if="game.icon" :src="game.icon" :alt="game.title" class="w-full h-full object-cover" />
              <span v-else class="text-red-500 font-bold text-xl">{{ game.title.charAt(0) }}</span>
              
              <!-- Badges on icon -->
              <div v-if="isAppleTVCompatible(game)" class="absolute -top-1 -right-1 bg-black text-white p-1 rounded-md shadow-sm border border-white">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-3 w-3" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M2 6a2 2 0 012-2h12a2 2 0 012 2v7a2 2 0 01-2 2H4a2 2 0 01-2-2V6zM14.553 7.106A1 1 0 0014 8v4a1 1 0 00.553.894l2 1A1 1 0 0018 13V7a1 1 0 00-1.447-.894l-2 1z" />
                </svg>
              </div>
            </div>
            
            <div class="flex justify-between items-start gap-2">
              <h3 class="text-lg font-bold text-gray-900 group-hover:text-red-600 transition-colors line-clamp-2 leading-tight mb-1">
                {{ game.title }}
              </h3>
              <div v-if="game.rating && game.rating !== 'N/A'" class="flex items-center gap-1 bg-amber-50 px-2 py-0.5 rounded-lg border border-amber-100">
                <span class="text-[10px] font-bold text-amber-600">★</span>
                <span class="text-[10px] font-bold text-amber-700">{{ typeof game.rating === 'number' ? game.rating.toFixed(1) : game.rating }}</span>
              </div>
            </div>
            
            <p class="text-sm font-semibold text-gray-500 mb-2">{{ game.developer }}</p>
            
            <div v-if="game.genres && game.genres.length > 0" class="flex flex-wrap gap-1 mb-3">
              <span v-for="genre in game.genres" :key="genre" class="text-[10px] bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded">
                {{ genre }}
              </span>
            </div>
            
            <div class="flex flex-wrap gap-2 mt-auto">
              <span v-if="game.status === 'Left Arcade'" class="text-[9px] font-black uppercase tracking-widest px-2 py-1 bg-amber-100 text-amber-700 rounded border border-amber-200">Legacy</span>
              <span v-else class="text-[9px] font-black uppercase tracking-widest px-2 py-1 bg-green-100 text-green-700 rounded border border-green-200">Active</span>
              <span v-if="isAppleTVCompatible(game)" class="text-[9px] font-black uppercase tracking-widest px-2 py-1 bg-gray-900 text-white rounded">TV Support</span>
              <span v-if="hasLocalMultiplayer(game)" class="text-[9px] font-black uppercase tracking-widest px-2 py-1 bg-red-100 text-red-700 rounded">Local Co-op</span>
            </div>
          </div>
          
          <div class="px-5 py-4 bg-gray-50 border-t border-gray-100 flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-gray-400">View Info</span>
            <span class="text-red-600 group-hover:translate-x-1 transition-transform">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M9 5l7 7-7 7" />
              </svg>
            </span>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="flex flex-col items-center justify-center py-32 bg-white rounded-3xl border border-dashed border-gray-300">
        <div class="text-gray-300 mb-4">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-16 w-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9.172 9.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </div>
        <h3 class="text-xl font-bold text-gray-900">No games found</h3>
        <p class="text-gray-500">Try changing your filters or search term.</p>
        <button @click="searchQuery = ''; filterAppleTV = false; filterLocalMultiplayer = false" class="mt-4 text-red-600 font-bold hover:underline">Clear all</button>
      </div>
    </main>

    <!-- Modal -->
    <Transition name="fade">
      <div v-if="selectedGame" class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 lg:p-8">
        <div class="absolute inset-0 bg-gray-900/60 backdrop-blur-sm" @click="closeDetails"></div>
        
        <div class="relative bg-white w-full max-w-4xl max-h-[90vh] rounded-3xl shadow-2xl overflow-hidden flex flex-col">
          <!-- Modal Header -->
          <div class="p-6 border-b border-gray-100 flex justify-between items-center">
            <div class="flex items-center gap-4">
              <div class="w-16 h-16 rounded-2xl overflow-hidden bg-gray-100 shrink-0">
                <img v-if="selectedGame.icon" :src="selectedGame.icon" class="w-full h-full object-cover" />
              </div>
              <div>
                <h2 class="text-xl sm:text-2xl font-black text-gray-900 leading-tight">{{ selectedGame.title }}</h2>
                <p class="text-red-600 font-bold text-sm sm:text-base">{{ selectedGame.developer }}</p>
              </div>
            </div>
            <button @click="closeDetails" class="p-2 hover:bg-gray-100 rounded-full transition-colors text-gray-400 shrink-0">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <!-- Modal Content -->
          <div class="flex-grow overflow-y-auto p-6">
            <div v-if="selectedGame.status === 'Left Arcade'" class="mb-6 bg-amber-50 border border-amber-200 p-4 rounded-2xl flex items-center gap-3">
              <div class="bg-amber-100 p-2 rounded-full">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-amber-600" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
                </svg>
              </div>
              <div>
                <p class="text-sm font-bold text-amber-900">This game has left Apple Arcade</p>
                <p class="text-xs text-amber-700">The link below may point to a non-arcade version or a search result.</p>
              </div>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
              <!-- Main Info -->
              <div class="lg:col-span-2 space-y-8">
                <section>
                  <h4 class="text-sm font-black uppercase tracking-widest text-gray-400 mb-3">About the game</h4>
                  <p class="text-gray-600 leading-relaxed whitespace-pre-line text-sm sm:text-base">{{ selectedGame.description || 'No description available.' }}</p>
                </section>

                <section v-if="selectedGame.screenshots && selectedGame.screenshots.length > 0">
                  <h4 class="text-sm font-black uppercase tracking-widest text-gray-400 mb-3">Screenshots</h4>
                  <div class="flex gap-4 overflow-x-auto pb-4 snap-x">
                    <img v-for="src in selectedGame.screenshots" :key="src" :src="src" class="h-48 sm:h-64 rounded-2xl shadow-lg snap-center" />
                  </div>
                </section>
              </div>

              <!-- Sidebar Info -->
              <div class="space-y-6">
                <div class="bg-gray-50 rounded-2xl p-5 space-y-4 border border-gray-100">
                  <div v-if="selectedGame.size" class="flex justify-between items-center text-sm">
                    <span class="text-gray-500 font-medium">Size</span>
                    <span class="text-gray-900 font-bold">{{ selectedGame.size }}</span>
                  </div>
                  <div v-if="selectedGame.ageRating" class="flex justify-between items-center text-sm">
                    <span class="text-gray-500 font-medium">Age</span>
                    <span class="text-gray-900 font-bold">{{ selectedGame.ageRating }}</span>
                  </div>
                  <div class="flex justify-between items-center text-sm">
                    <span class="text-gray-500 font-medium">Category</span>
                    <span class="text-gray-900 font-bold">Games</span>
                  </div>
                  <div v-if="isAppleTVCompatible(selectedGame)" class="pt-2 border-t border-gray-200 flex items-center gap-2 text-green-600">
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                      <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                    </svg>
                    <span class="text-xs font-bold uppercase tracking-widest text-gray-900">Apple TV Support</span>
                  </div>
                </div>

                <section v-if="selectedGame.devices && selectedGame.devices.length > 0">
                  <h4 class="text-xs font-black uppercase tracking-widest text-gray-400 mb-3">Compatible with</h4>
                  <div class="flex flex-wrap gap-2">
                    <span v-for="device in selectedGame.devices.slice(0, 12)" :key="device" class="text-[10px] bg-white border border-gray-200 px-2 py-1 rounded text-gray-600">
                      {{ device.replace('iPhone', '').replace('iPad', '').replace('AppleTV', 'TV').replace('-', ' ') }}
                    </span>
                    <span v-if="selectedGame.devices.length > 12" class="text-[10px] text-gray-400 ml-1">+ more</span>
                  </div>
                </section>
                
                <button 
                  @click="openStore(selectedGame.url)"
                  class="w-full bg-red-600 hover:bg-red-700 text-white font-black py-4 rounded-2xl shadow-lg shadow-red-600/20 transition-all flex items-center justify-center gap-2"
                >
                  App Store
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                    <path d="M11 3a1 1 0 100 2h2.586l-6.293 6.293a1 1 0 101.414 1.414L15 6.414V9a1 1 0 102 0V4a1 1 0 00-1-1h-5z" />
                    <path d="M5 5a2 2 0 00-2 2v8a2 2 0 002 2h8a2 2 0 002-2v-3a1 1 0 10-2 0v3H5V7h3a1 1 0 000-2H5z" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style>
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;  
  overflow: hidden;
}

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #e5e7eb; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #d1d5db; }
</style>
