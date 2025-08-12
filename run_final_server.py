#!/usr/bin/env python3
# Final Optimized Server - Production Ready

import sys
import os
import time

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Final optimized server launcher"""
    print("🍵 Çay Sipariş Sistemi - Final Optimized Server v2.1")
    print("=" * 55)
    
    start_time = time.time()
    
    try:
        # Import performance boost
        from performance_boost import apply_performance_patches
        apply_performance_patches()
        
        # Import and run optimized server
        from optimized_server_app.main import main as server_main
        
        startup_time = time.time() - start_time
        print(f"⚡ Server hazır! Başlangıç süresi: {startup_time:.2f} saniye")
        print("🚀 Performans optimizasyonları aktif")
        print("🔧 Admin paneli mevcut")
        print("-" * 55)
        
        # Run the server
        server_main()
        
    except KeyboardInterrupt:
        print("\n👋 Server kullanıcı tarafından kapatıldı")
    except ImportError as e:
        print(f"❌ Import hatası: {e}")
        print("Gerekli modüllerin yüklü olduğundan emin olun")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Server başlangıç hatası: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        print("🔄 Server temizliği...")
        print("✅ Server başarıyla kapatıldı")

if __name__ == "__main__":
    main()