/* ============================================================
   AI ACADEMY — Complete Interactive JavaScript
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

    // ============================================================
    // 1. PRELOADER
    // ============================================================
    const preloader = document.getElementById('preloader');
    if (preloader) {
        window.addEventListener('load', () => {
            preloader.style.opacity = '0';
            preloader.style.visibility = 'hidden';
            setTimeout(() => preloader.remove(), 600);
        });
        // Fallback: hide after 2.5s even if load never fires
        setTimeout(() => {
            preloader.style.opacity = '0';
            preloader.style.visibility = 'hidden';
        }, 2500);
    }

    // ============================================================
    // 2. SCROLL PROGRESS BAR
    // ============================================================
    const scrollProgress = document.getElementById('scroll-progress');
    if (scrollProgress) {
        window.addEventListener('scroll', () => {
            const scrollTop = window.pageYOffset;
            const docHeight = document.documentElement.scrollHeight - window.innerHeight;
            const pct = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
            scrollProgress.style.width = pct + '%';
        }, { passive: true });
    }

    // ============================================================
    // 3. NAVBAR — scroll glass effect + hide-on-scroll-down
    // ============================================================
    // HTML uses <header class="header"> — select by tag/class
    const navbar = document.querySelector('header');
    let lastScrollY = 0;

    if (navbar) {
        window.addEventListener('scroll', () => {
            const currentY = window.pageYOffset;

            if (currentY > 60) {
                navbar.style.backdropFilter = 'blur(24px)';
                navbar.style.webkitBackdropFilter = 'blur(24px)';
                navbar.style.backgroundColor = 'rgba(3,0,20,0.85)';
                navbar.style.boxShadow = '0 4px 30px rgba(0,0,0,0.6)';
                navbar.style.borderBottomColor = 'rgba(255,255,255,0.06)';
            } else {
                navbar.style.backgroundColor = 'rgba(3,0,20,0.4)';
                navbar.style.boxShadow = 'none';
                navbar.style.borderBottomColor = 'rgba(255,255,255,0.03)';
            }

            // Hide on scroll down, reveal on scroll up
            if (currentY > 200) {
                if (currentY > lastScrollY + 5) {
                    navbar.style.transform = 'translateY(-100%)';
                } else if (currentY < lastScrollY - 5) {
                    navbar.style.transform = 'translateY(0)';
                }
            } else {
                navbar.style.transform = 'translateY(0)';
            }

            lastScrollY = currentY;
        }, { passive: true });
    }

    // ============================================================
    // 4. MOBILE MENU
    // ============================================================
    // HTML IDs: mobileMenuOpen, mobileMenu, mobileMenuClose, mobileMenuBackdrop
    const mobileToggle  = document.getElementById('mobileMenuOpen');
    const mobileMenu    = document.getElementById('mobileMenu');
    const mobileClose   = document.getElementById('mobileMenuClose');
    const mobileBackdrop = document.getElementById('mobileMenuBackdrop');

    const openMobileMenu = () => {
        mobileMenu?.classList.remove('hidden');
        mobileBackdrop?.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
        setTimeout(() => {
            mobileMenu?.classList.add('flex');
            mobileMenu?.style.setProperty('transform', 'translateX(0)');
            mobileBackdrop?.classList.add('opacity-100');
        }, 10);
    };

    const closeMobileMenu = () => {
        mobileMenu?.style.setProperty('transform', 'translateX(100%)');
        mobileBackdrop?.classList.remove('opacity-100');
        setTimeout(() => {
            mobileMenu?.classList.add('hidden');
            mobileMenu?.classList.remove('flex');
            mobileBackdrop?.classList.add('hidden');
            document.body.style.overflow = '';
        }, 300);
    };

    mobileToggle?.addEventListener('click', openMobileMenu);
    mobileClose?.addEventListener('click', closeMobileMenu);
    mobileBackdrop?.addEventListener('click', closeMobileMenu);

    // Close mobile links
    mobileMenu?.querySelectorAll('a').forEach(link => {
        link.addEventListener('click', closeMobileMenu);
    });

    // Close on ESC
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeMobileMenu();
            closeAllModals();
        }
    });

    // ============================================================
    // 5. SMOOTH SCROLL FOR NAV ANCHORS
    // ============================================================
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', (e) => {
            const id = anchor.getAttribute('href');
            if (!id || id === '#') return;
            const target = document.querySelector(id);
            if (target) {
                e.preventDefault();
                closeMobileMenu();
                const offset = 88;
                const top = target.getBoundingClientRect().top + window.pageYOffset - offset;
                window.scrollTo({ top, behavior: 'smooth' });
            }
        });
    });

    // ============================================================
    // 6. SCROLL REVEAL — IntersectionObserver
    // ============================================================
    const revealEls = document.querySelectorAll('.reveal-init');

    const revealObs = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
                revealObs.unobserve(entry.target);
            }
        });
    }, { threshold: 0.12 });

    revealEls.forEach(el => revealObs.observe(el));

    // ============================================================
    // 7. COURSE CATEGORY FILTER
    // ============================================================
    // HTML uses class="course-tab-btn" and data-category attribute
    const filterBtns  = document.querySelectorAll('.course-tab-btn');
    const courseCards  = document.querySelectorAll('.course-card');

    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // Update active button state
            filterBtns.forEach(b => {
                b.classList.remove('bg-purple-600', 'text-white', 'shadow-md');
                b.classList.add('text-slate-400');
            });
            btn.classList.remove('text-slate-400');
            btn.classList.add('bg-purple-600', 'text-white', 'shadow-md');

            // HTML uses data-category (not data-filter)
            const cat = btn.getAttribute('data-category');

            courseCards.forEach(card => {
                const cardCat = card.getAttribute('data-cat');
                if (cat === 'all' || cardCat === cat) {
                    card.style.display = 'flex';
                    setTimeout(() => {
                        card.style.opacity = '1';
                        card.style.transform = 'scale(1) translateY(0)';
                    }, 20);
                } else {
                    card.style.opacity = '0';
                    card.style.transform = 'scale(0.96) translateY(12px)';
                    setTimeout(() => { card.style.display = 'none'; }, 300);
                }
            });
        });
    });

    // Set initial card transitions
    courseCards.forEach(card => {
        card.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
    });

    // ============================================================
    // 8. ODOMETER / COUNTER ANIMATION
    // ============================================================
    const odometerEls = document.querySelectorAll('.odometer');
    let countersStarted = false;

    const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);

    const animateCounter = (el) => {
        const target = parseInt(el.getAttribute('data-count'), 10);
        if (isNaN(target)) return;
        const duration = 2200;
        const startTime = performance.now();

        const tick = (now) => {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            el.textContent = Math.round(easeOutCubic(progress) * target);
            if (progress < 1) requestAnimationFrame(tick);
            else el.textContent = target;
        };
        requestAnimationFrame(tick);
    };

    const counterSection = document.querySelector('.odometer')?.closest('section');
    if (counterSection && odometerEls.length) {
        const counterObs = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !countersStarted) {
                    countersStarted = true;
                    odometerEls.forEach(el => animateCounter(el));
                    counterObs.disconnect();
                }
            });
        }, { threshold: 0.3 });
        counterObs.observe(counterSection);
    }

    // ============================================================
    // 9. FAQ ACCORDION
    // ============================================================
    const faqItems = document.querySelectorAll('.faq-item');

    faqItems.forEach(item => {
        const btn  = item.querySelector('button');
        const icon = item.querySelector('.faq-icon');

        btn?.addEventListener('click', () => {
            const isActive = item.classList.contains('active');

            // Close all
            faqItems.forEach(f => {
                f.classList.remove('active');
                f.querySelector('.faq-icon')?.classList.remove('rotate-45');
            });

            // Toggle current
            if (!isActive) {
                item.classList.add('active');
                icon?.classList.add('rotate-45');
            }
        });
    });

    // ============================================================
    // 10. TESTIMONIAL CAROUSEL
    // ============================================================
    const track    = document.getElementById('carouselTrack');
    const prevBtn  = document.getElementById('carouselPrev');
    const nextBtn  = document.getElementById('carouselNext');

    if (track && prevBtn && nextBtn) {
        let currentIndex = 0;

        const getVisibleCount = () => {
            if (window.innerWidth >= 1024) return 3;
            if (window.innerWidth >= 768)  return 2;
            return 1;
        };

        const getItemCount = () => track.children.length;

        const getMaxIndex = () => Math.max(0, getItemCount() - getVisibleCount());

        const scrollToIndex = (idx) => {
            const itemWidth = track.offsetWidth / getVisibleCount();
            track.scrollTo({ left: itemWidth * idx, behavior: 'smooth' });
        };

        nextBtn.addEventListener('click', () => {
            currentIndex = currentIndex >= getMaxIndex() ? 0 : currentIndex + 1;
            scrollToIndex(currentIndex);
        });

        prevBtn.addEventListener('click', () => {
            currentIndex = currentIndex <= 0 ? getMaxIndex() : currentIndex - 1;
            scrollToIndex(currentIndex);
        });

        // Auto-play every 5s
        let autoPlay = setInterval(() => {
            currentIndex = currentIndex >= getMaxIndex() ? 0 : currentIndex + 1;
            scrollToIndex(currentIndex);
        }, 5000);

        track.addEventListener('mouseenter', () => clearInterval(autoPlay));
        track.addEventListener('mouseleave', () => {
            autoPlay = setInterval(() => {
                currentIndex = currentIndex >= getMaxIndex() ? 0 : currentIndex + 1;
                scrollToIndex(currentIndex);
            }, 5000);
        });

        // Touch swipe support
        let touchStartX = 0;
        track.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].clientX;
        }, { passive: true });
        track.addEventListener('touchend', (e) => {
            const delta = touchStartX - e.changedTouches[0].clientX;
            if (Math.abs(delta) > 40) {
                if (delta > 0) nextBtn.click();
                else prevBtn.click();
            }
        }, { passive: true });
    }

    // ============================================================
    // 11. MODAL HANDLERS (Login / Register & localStorage Auth)
    // ============================================================
    const loginPopup    = document.getElementById('loginPopup');
    const registerPopup = document.getElementById('registerPopup');

    const openModal = (modal) => {
        if (!modal) return;
        modal.classList.remove('hidden');
        setTimeout(() => modal.classList.add('opacity-100'), 10);
        document.body.style.overflow = 'hidden';
    };

    const closeAllModals = () => {
        [loginPopup, registerPopup].forEach(modal => {
            if (modal) {
                modal.classList.remove('opacity-100');
                setTimeout(() => modal.classList.add('hidden'), 250);
            }
        });
        document.body.style.overflow = '';
    };

    // Open login modal — HTML uses id="loginBtn" and id="mobileLoginBtn"
    document.getElementById('loginBtn')?.addEventListener('click', () => openModal(loginPopup));
    document.getElementById('mobileLoginBtn')?.addEventListener('click', () => {
        closeMobileMenu();
        openModal(loginPopup);
    });

    // Open register modal — HTML uses id="registerBtn" and id="mobileRegisterBtn"
    document.getElementById('registerBtn')?.addEventListener('click', () => openModal(registerPopup));
    document.getElementById('mobileRegisterBtn')?.addEventListener('click', () => {
        closeMobileMenu();
        openModal(registerPopup);
    });

    // Close modals by clicking the backdrop (the outer overlay)
    [loginPopup, registerPopup].forEach(modal => {
        modal?.addEventListener('click', (e) => {
            if (e.target === modal) closeAllModals();
        });
    });

    // Close buttons inside modals — id="loginClose" and id="registerClose"
    document.getElementById('loginClose')?.addEventListener('click', closeAllModals);
    document.getElementById('registerClose')?.addEventListener('click', closeAllModals);

    // Helper functions for Users storage
    const getUsers = () => {
        const users = localStorage.getItem('ai_users');
        return users ? JSON.parse(users) : [];
    };

    const saveUsers = (users) => {
        localStorage.setItem('ai_users', JSON.stringify(users));
    };

    // Register Form Handler
    const registerForm = document.getElementById('registerForm');
    registerForm?.addEventListener('submit', (e) => {
        e.preventDefault();
        const nameVal = document.getElementById('registerName')?.value.trim();
        const phoneVal = document.getElementById('registerPhone')?.value.trim();
        const passwordVal = document.getElementById('registerPassword')?.value;
        const courseVal = document.getElementById('registerCourse')?.value;

        if (!nameVal || !phoneVal || !passwordVal) {
            alert("Barcha maydonlarni to'ldiring!");
            return;
        }

        const users = getUsers();
        // Check if user already exists
        const exists = users.find(u => u.phone === phoneVal);
        if (exists) {
            alert("Ushbu telefon raqam bilan ro'yxatdan o'tilgan!");
            return;
        }

        const newUser = {
            id: 'u_' + Date.now(),
            name: nameVal,
            phone: phoneVal,
            password: passwordVal,
            course: courseVal,
            status: 'pending', // default pending until approved by admin
            lessonsUnlocked: 0, // default no lessons unlocked
            registeredAt: new Date().toISOString()
        };

        users.push(newUser);
        saveUsers(users);

        alert("Muvaffaqiyatli ro'yxatdan o'tdingiz! Admin tasdiqlashini kuting. Telefon raqamingiz va parolingiz bilan shaxsiy kabinetga kirishingiz mumkin.");
        closeAllModals();
        registerForm.reset();
        
        // Auto-fill login username to make it easy
        const loginUserEl = document.getElementById('loginUsername');
        if (loginUserEl) {
            loginUserEl.value = phoneVal;
        }
        openModal(loginPopup);
    });

    // Login Form Handler
    const loginForm = document.getElementById('loginForm');
    loginForm?.addEventListener('submit', (e) => {
        e.preventDefault();
        const usernameVal = document.getElementById('loginUsername')?.value.trim();
        const passwordVal = document.getElementById('loginPassword')?.value;

        if (!usernameVal || !passwordVal) {
            alert("Barcha maydonlarni to'ldiring!");
            return;
        }

        // Admin Auth
        if (usernameVal === 'admin' && passwordVal === 'Admin@2026') {
            localStorage.setItem('ai_session', JSON.stringify({
                userId: 'admin',
                role: 'admin'
            }));
            window.location.href = '/admin_panel/';
            return;
        }

        // Student Auth
        const users = getUsers();
        const user = users.find(u => u.phone === usernameVal && u.password === passwordVal);

        if (user) {
            localStorage.setItem('ai_session', JSON.stringify({
                userId: user.id,
                role: 'student'
            }));
            window.location.href = '/dashboard/';
        } else {
            alert("Telefon raqami yoki parol noto'g'ri!");
        }
    });

    // ============================================================
    // 12. CONTACT FORM — submit handler
    // ============================================================
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const btn = contactForm.querySelector('button[type="submit"]');
            const originalText = btn.textContent;

            btn.textContent = 'Yuborilmoqda…';
            btn.disabled = true;
            btn.classList.add('opacity-70');

            // Simulate async submission
            setTimeout(() => {
                btn.textContent = '✓ Muvaffaqiyatli Yuborildi!';
                btn.classList.remove('bg-purple-600', 'hover:bg-purple-500');
                btn.classList.add('bg-teal-600');
                contactForm.reset();

                setTimeout(() => {
                    btn.textContent = originalText;
                    btn.disabled = false;
                    btn.classList.remove('opacity-70', 'bg-teal-600');
                    btn.classList.add('bg-purple-600', 'hover:bg-purple-500');
                }, 3500);
            }, 1200);
        });
    }

    // ============================================================
    // 13. ACTIVE NAV LINK on scroll (sections highlight)
    // ============================================================
    const sections    = document.querySelectorAll('section[id]');
    const navLinks    = document.querySelectorAll('nav a[href^="#"]');

    const activateNavLink = () => {
        const scrollY = window.pageYOffset;
        sections.forEach(section => {
            const top    = section.offsetTop - 110;
            const bottom = top + section.offsetHeight;
            if (scrollY >= top && scrollY < bottom) {
                navLinks.forEach(link => {
                    link.classList.remove('text-white');
                    link.classList.add('text-slate-400');
                    if (link.getAttribute('href') === '#' + section.id) {
                        link.classList.remove('text-slate-400');
                        link.classList.add('text-white');
                    }
                });
            }
        });
    };

    window.addEventListener('scroll', activateNavLink, { passive: true });

    // ============================================================
    // 14. MEGA-MENU keyboard navigation (accessibility)
    // ============================================================
    document.querySelectorAll('.mega-menu-trigger').forEach(trigger => {
        trigger.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                trigger.closest('.group')?.classList.toggle('force-open');
            }
        });
    });

    // ============================================================
    // 15. HERO PLAY BUTTON — video modal (placeholder)
    // ============================================================
    const heroPlayBtn = document.getElementById('heroPlayBtn');
    if (heroPlayBtn) {
        heroPlayBtn.addEventListener('click', () => {
            // Opens register popup as video CTA fallback
            registerPopup?.classList.remove('hidden');
            setTimeout(() => registerPopup?.classList.add('opacity-100'), 10);
            document.body.style.overflow = 'hidden';
        });
    }

    // ============================================================
    // 16. CONSOLE BRANDING
    // ============================================================
    console.log(
        '%c AI ACADEMY ',
        'background:linear-gradient(135deg,#452FF4,#06B6D4);color:#fff;font-size:1.4rem;font-weight:900;padding:10px 20px;border-radius:8px;font-family:Outfit,sans-serif;letter-spacing:2px;'
    );
    console.log('%c Sun\'iy Intellekt Akademiyasi — aiacademy.uz ', 'color:#6d28d9;font-size:0.8rem;');

});
