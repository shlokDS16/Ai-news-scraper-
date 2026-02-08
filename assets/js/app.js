const { createApp, ref, computed, onMounted, watch, nextTick } = Vue;

createApp({
    setup() {
        const articles = ref([]);
        const loading = ref(true);
        const filter = ref('all');
        const lastUpdated = ref(null);

        const savedIds = ref(new Set(JSON.parse(localStorage.getItem('saved_articles') || '[]')));
        const deletedIds = ref(new Set(JSON.parse(localStorage.getItem('deleted_articles') || '[]')));

        // High-Quality Fallback Images (Cyber/Tech/AI)
        const placeholders = [
            "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?q=80&w=1965&auto=format&fit=crop", // AI Brain
            "https://images.unsplash.com/photo-1677442136019-21780ecad995?q=80&w=1932&auto=format&fit=crop", // Abstract AI
            "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?q=80&w=2070&auto=format&fit=crop", // Cyberpunk City
            "https://images.unsplash.com/photo-1518770660439-4636190af475?q=80&w=2070&auto=format&fit=crop", // Chip
            "https://images.unsplash.com/photo-1614728263952-84ea256f9679?q=80&w=1908&auto=format&fit=crop"  // Neon Network
        ];

        const getPlaceholder = (article) => {
            // Deterministic random based on ID or title length
            const index = (article.title.length + (article.id ? article.id.charCodeAt(0) : 0)) % placeholders.length;
            return placeholders[index];
        };

        const fetchData = async () => {
            loading.value = true;
            try {
                const response = await fetch('./data/articles.json?t=' + new Date().getTime());
                const data = await response.json();

                // Filter out deleted articles immediately
                const allArticles = data.articles.filter(a => !deletedIds.value.has(a.id));

                articles.value = allArticles.map(article => ({
                    ...article,
                    is_saved: savedIds.value.has(article.id)
                }));

                lastUpdated.value = data.last_updated;
            } catch (error) {
                console.error("Failed to fetch articles:", error);
            } finally {
                loading.value = false;
                await nextTick();
                lucide.createIcons();
            }
        };

        const toggleSave = (article) => {
            article.is_saved = !article.is_saved;
            if (article.is_saved) {
                savedIds.value.add(article.id);
            } else {
                savedIds.value.delete(article.id);
            }
            saveToLocalStorage();
        };

        const deleteArticle = (article) => {
            // Add to deleted set
            deletedIds.value.add(article.id);
            // Remove from current view
            articles.value = articles.value.filter(a => a.id !== article.id);

            saveToLocalStorage();
        };

        const saveToLocalStorage = () => {
            localStorage.setItem('saved_articles', JSON.stringify([...savedIds.value]));
            localStorage.setItem('deleted_articles', JSON.stringify([...deletedIds.value]));
        };

        const filteredArticles = computed(() => {
            if (filter.value === 'all') return articles.value;
            if (filter.value === 'saved') return articles.value.filter(a => a.is_saved);
            return articles.value.filter(a => a.source === filter.value);
        });

        const savedCount = computed(() => savedIds.value.size);

        // Utilities
        const timeAgo = (isoString) => {
            if (!isoString) return '';
            const date = new Date(isoString);
            const now = new Date();
            const seconds = Math.floor((now - date) / 1000);

            if (seconds < 60) return 'Just now';
            const minutes = Math.floor(seconds / 60);
            if (minutes < 60) return `${minutes}m ago`;
            const hours = Math.floor(minutes / 60);
            if (hours < 24) return `${hours}h ago`;
            return `${Math.floor(hours / 24)}d ago`;
        };

        watch(filter, async () => {
            await nextTick();
            lucide.createIcons();
        });

        watch(articles, async () => {
            await nextTick();
            lucide.createIcons();
        }, { deep: true });

        onMounted(() => {
            fetchData();
        });

        return {
            articles,
            loading,
            filter,
            lastUpdated,
            filteredArticles,
            toggleSave,
            savedCount,
            refreshData: fetchData,
            timeAgo,
            getPlaceholder,
            deleteArticle
        };
    }
}).mount('#app');
