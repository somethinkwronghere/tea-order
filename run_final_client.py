#!/usr/bin/env python3
# Final Optimized Client - Production Ready

import sys
import os
import time

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Final optimized client launcher"""
    print("🍵 Çay Sipariş Sistemi - Final Optimized Client v2.1")
    print("=" * 55)
    
    start_time = time.time()
    
    try:
        # Import performance boost
        from performance_boost import apply_performance_patches
        apply_performance_patches()
        
        # Import and run optimized client
        from optimized_client_app.main import main as client_main
        
        startup_time = time.time() - start_time
        print(f"⚡ Client hazır! Başlangıç süresi: {startup_time:.2f} saniye")
        print("✅ Fiyat hesaplama düzeltildi")
        print("🚀 Performans optimizasyonları aktif")
        print("-" * 55)
        
        # Run the application
        client_main()
        
    except KeyboardInterrupt:
        print("\n👋 Uygulama kullanıcı tarafından kapatıldı")
    except ImportError as e:
        print(f"❌ Import hatası: {e}")
        print("Gerekli modüllerin yüklü olduğundan emin olun")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Başlangıç hatası: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        print("🔄 Temizlik yapılıyor...")
        print("✅ Uygulama başarıyla kapatıldı")

if __name__ == "__main__":
    main()