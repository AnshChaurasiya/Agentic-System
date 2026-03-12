/**
 * Landing Page
 * 
 * The home page of the application with interactive animations and modern design.
 */

'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Card, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { ThemeToggle } from '@/components/theme-toggle';
import { 
  Shield, 
  Zap, 
  Box, 
  BarChart3, 
  FileCode, 
  Users,
  ArrowRight,
  Cpu
} from 'lucide-react';

// Interactive background component with mouse tracking
function InteractiveBackground() {
  const mouseX = useMotionValue(0);
  const mouseY = useMotionValue(0);
  
  const springConfig = { damping: 25, stiffness: 150 };
  const x = useSpring(mouseX, springConfig);
  const y = useSpring(mouseY, springConfig);

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      const { clientX, clientY } = e;
      const { innerWidth, innerHeight } = window;
      // Normalize to -0.5 to 0.5
      mouseX.set((clientX / innerWidth) - 0.5);
      mouseY.set((clientY / innerHeight) - 0.5);
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, [mouseX, mouseY]);

  // Transform mouse position to gradient positions
  const gradientX = useTransform(x, [-0.5, 0.5], ['20%', '80%']);
  const gradientY = useTransform(y, [-0.5, 0.5], ['20%', '80%']);
  
  // Orb movements
  const orb1X = useTransform(x, [-0.5, 0.5], ['-10%', '10%']);
  const orb1Y = useTransform(y, [-0.5, 0.5], ['-10%', '10%']);
  const orb2X = useTransform(x, [-0.5, 0.5], ['10%', '-10%']);
  const orb2Y = useTransform(y, [-0.5, 0.5], ['5%', '-5%']);
  const orb3X = useTransform(x, [-0.5, 0.5], ['-5%', '15%']);
  const orb3Y = useTransform(y, [-0.5, 0.5], ['10%', '-10%']);

  return (
    <div className="fixed inset-0 -z-10 overflow-hidden">
      {/* Base gradient */}
      <div className="absolute inset-0 bg-gradient-to-br from-background via-background to-background" />
      
      {/* Interactive gradient spot */}
      <motion.div
        className="absolute w-[800px] h-[800px] rounded-full opacity-30 dark:opacity-20 blur-[120px]"
        style={{
          background: 'radial-gradient(circle, hsl(var(--primary)) 0%, transparent 70%)',
          left: gradientX,
          top: gradientY,
          transform: 'translate(-50%, -50%)',
        }}
      />
      
      {/* Floating orbs */}
      <motion.div
        className="absolute w-[400px] h-[400px] rounded-full opacity-20 dark:opacity-10 blur-[80px]"
        style={{
          background: 'radial-gradient(circle, #14b8a6 0%, transparent 70%)', // teal-500
          left: '15%',
          top: '20%',
          x: orb1X,
          y: orb1Y,
        }}
      />
      <motion.div
        className="absolute w-[500px] h-[500px] rounded-full opacity-15 dark:opacity-10 blur-[100px]"
        style={{
          background: 'radial-gradient(circle, #06b6d4 0%, transparent 70%)', // cyan-500
          right: '10%',
          top: '30%',
          x: orb2X,
          y: orb2Y,
        }}
      />
      <motion.div
        className="absolute w-[350px] h-[350px] rounded-full opacity-20 dark:opacity-10 blur-[70px]"
        style={{
          background: 'radial-gradient(circle, #10b981 0%, transparent 70%)', // emerald-500
          left: '50%',
          bottom: '10%',
          x: orb3X,
          y: orb3Y,
        }}
      />

      {/* Grid pattern overlay */}
      <div 
        className="absolute inset-0 opacity-[0.02] dark:opacity-[0.03]"
        style={{
          backgroundImage: `linear-gradient(hsl(var(--foreground)) 1px, transparent 1px),
                           linear-gradient(90deg, hsl(var(--foreground)) 1px, transparent 1px)`,
          backgroundSize: '60px 60px',
        }}
      />

      {/* Noise texture */}
      <div className="absolute inset-0 opacity-[0.015] dark:opacity-[0.02] mix-blend-overlay">
        <svg className="w-full h-full">
          <filter id="noise">
            <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="4" stitchTiles="stitch"/>
          </filter>
          <rect width="100%" height="100%" filter="url(#noise)" />
        </svg>
      </div>
    </div>
  );
}

// Floating particles component
function FloatingParticles() {
  const particles = Array.from({ length: 20 }, (_, i) => ({
    id: i,
    size: Math.random() * 4 + 2,
    x: Math.random() * 100,
    y: Math.random() * 100,
    duration: Math.random() * 20 + 15,
    delay: Math.random() * 5,
  }));

  return (
    <div className="fixed inset-0 -z-5 overflow-hidden pointer-events-none">
      {particles.map((particle) => (
        <motion.div
          key={particle.id}
          className="absolute rounded-full bg-primary/20 dark:bg-primary/10"
          style={{
            width: particle.size,
            height: particle.size,
            left: `${particle.x}%`,
            top: `${particle.y}%`,
          }}
          animate={{
            y: [0, -30, 0],
            x: [0, Math.random() * 20 - 10, 0],
            opacity: [0.2, 0.5, 0.2],
          }}
          transition={{
            duration: particle.duration,
            delay: particle.delay,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        />
      ))}
    </div>
  );
}

const fadeInUp = {
  initial: { opacity: 0, y: 30 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.7, ease: [0.25, 0.46, 0.45, 0.94] }
};

const staggerChildren = {
  animate: {
    transition: {
      staggerChildren: 0.12
    }
  }
};

export default function HomePage() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <div className="min-h-screen relative">
      {/* Interactive Background */}
      {mounted && <InteractiveBackground />}
      {mounted && <FloatingParticles />}

      {/* Header/Navigation */}
      <motion.header 
        className="border-b border-border/40 backdrop-blur-md bg-background/60 sticky top-0 z-50"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        <div className="container flex h-16 items-center justify-between">
          <Link href="/" className="flex items-center gap-2 group">
            <motion.div 
              className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-teal-500 to-cyan-600 text-white font-bold text-lg shadow-lg shadow-teal-500/25 group-hover:shadow-xl group-hover:shadow-teal-500/30 transition-all"
              whileHover={{ scale: 1.05, rotate: 5 }}
              whileTap={{ scale: 0.95 }}
            >
              <Cpu className="h-5 w-5" />
            </motion.div>
            <span className="font-bold text-xl">
              Local AI Agent Platform
            </span>
          </Link>
          <nav className="flex items-center gap-3">
            <ThemeToggle />
            <Button variant="ghost" asChild className="hover:bg-accent/50">
              <Link href="/auth/sign-in">Sign In</Link>
            </Button>
            <Button asChild className="bg-gradient-to-r from-teal-500 to-cyan-600 hover:from-teal-600 hover:to-cyan-700 shadow-md shadow-teal-500/25 hover:shadow-lg hover:shadow-teal-500/30 transition-all border-0">
              <Link href="/auth/sign-up">Get Started</Link>
            </Button>
          </nav>
        </div>
      </motion.header>

      {/* Hero Section */}
      <section className="section py-24 md:py-36 relative">
        <div className="container relative z-10">
          <motion.div 
            className="mx-auto max-w-4xl text-center space-y-8"
            initial="initial"
            animate="animate"
            variants={staggerChildren}
          >
            <motion.div 
              variants={fadeInUp} 
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-teal-500/30 bg-teal-500/10 text-teal-600 dark:text-teal-400 text-sm font-medium"
            >
              <motion.span
                animate={{ rotate: 360 }}
                transition={{ duration: 8, repeat: Infinity, ease: 'linear' }}
              >
                <Cpu className="h-4 w-4" />
              </motion.span>
              <span>Privacy-First AI Platform</span>
            </motion.div>
            
            <motion.h1 
              variants={fadeInUp}
              className="text-5xl font-extrabold tracking-tight sm:text-6xl md:text-7xl lg:text-8xl"
            >
              Build AI Agents{' '}
              <span className="relative">
                <span className="bg-gradient-to-r from-teal-500 via-cyan-500 to-emerald-500 bg-clip-text text-transparent">
                  Locally
                </span>
                <motion.span
                  className="absolute -bottom-2 left-0 right-0 h-1 bg-gradient-to-r from-teal-500 via-cyan-500 to-emerald-500 rounded-full"
                  initial={{ scaleX: 0 }}
                  animate={{ scaleX: 1 }}
                  transition={{ duration: 0.8, delay: 0.5 }}
                />
              </span>
            </motion.h1>
            
            <motion.p 
              variants={fadeInUp}
              className="text-xl text-muted-foreground md:text-2xl max-w-2xl mx-auto leading-relaxed"
            >
              Create, manage, and deploy intelligent AI agents on your own
              hardware. <span className="text-foreground font-semibold">Privacy-first</span>, optimized for low-end systems, with
              hybrid cloud execution.
            </motion.p>
            
            <motion.div 
              variants={fadeInUp}
              className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4"
            >
              <Button 
                size="lg" 
                className="text-lg px-8 bg-gradient-to-r from-teal-500 to-cyan-600 hover:from-teal-600 hover:to-cyan-700 shadow-lg shadow-teal-500/25 hover:shadow-xl hover:shadow-teal-500/30 transition-all group border-0" 
                asChild
              >
                <Link href="/auth/sign-up">
                  Get Started Free
                  <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
                </Link>
              </Button>
              <Button 
                size="lg" 
                variant="outline" 
                className="text-lg px-8 border-2 border-border/60 hover:bg-accent/50 hover:border-teal-500/30 transition-all backdrop-blur-sm" 
                asChild
              >
                <Link href="/auth/sign-in">
                  Sign In
                </Link>
              </Button>
            </motion.div>

            {/* Stats */}
            <motion.div 
              variants={fadeInUp}
              className="grid grid-cols-3 gap-8 pt-16 max-w-2xl mx-auto"
            >
              <motion.div 
                className="text-center group cursor-default"
                whileHover={{ scale: 1.05 }}
              >
                <div className="text-3xl md:text-4xl font-bold bg-gradient-to-br from-teal-500 to-teal-600 bg-clip-text text-transparent group-hover:from-teal-400 group-hover:to-teal-500 transition-all">100%</div>
                <div className="text-sm text-muted-foreground mt-1">Private</div>
              </motion.div>
              <motion.div 
                className="text-center border-x border-border/40 group cursor-default"
                whileHover={{ scale: 1.05 }}
              >
                <div className="text-3xl md:text-4xl font-bold bg-gradient-to-br from-cyan-500 to-cyan-600 bg-clip-text text-transparent group-hover:from-cyan-400 group-hover:to-cyan-500 transition-all">8GB+</div>
                <div className="text-sm text-muted-foreground mt-1">Min RAM</div>
              </motion.div>
              <motion.div 
                className="text-center group cursor-default"
                whileHover={{ scale: 1.05 }}
              >
                <div className="text-3xl md:text-4xl font-bold bg-gradient-to-br from-emerald-500 to-emerald-600 bg-clip-text text-transparent group-hover:from-emerald-400 group-hover:to-emerald-500 transition-all">Offline</div>
                <div className="text-sm text-muted-foreground mt-1">Ready</div>
              </motion.div>
            </motion.div>
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="section py-24 relative">
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-muted/30 to-transparent" />
        <div className="container relative z-10">
          <motion.div 
            className="mx-auto max-w-6xl"
            initial="initial"
            whileInView="animate"
            viewport={{ once: true, margin: "-100px" }}
            variants={staggerChildren}
          >
            <motion.div variants={fadeInUp} className="text-center mb-16">
              <h2 className="text-4xl font-bold mb-4">
                Why Choose Local AI Agents?
              </h2>
              <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
                Everything you need to build powerful AI agents without compromising privacy or performance
              </p>
            </motion.div>
            
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
              {[
                {
                  icon: Shield,
                  title: "Privacy First",
                  description: "Your data never leaves your machine. Run AI models locally with complete data sovereignty.",
                  gradient: "from-teal-500 to-teal-600",
                  shadow: "shadow-teal-500/20"
                },
                {
                  icon: Zap,
                  title: "Optimized Performance",
                  description: "Designed for low-end systems (8-16GB RAM). Smart resource management and efficient algorithms.",
                  gradient: "from-cyan-500 to-cyan-600",
                  shadow: "shadow-cyan-500/20"
                },
                {
                  icon: Box,
                  title: "Hybrid Execution",
                  description: "Seamlessly switch between local models and cloud APIs. Best of both worlds.",
                  gradient: "from-emerald-500 to-emerald-600",
                  shadow: "shadow-emerald-500/20"
                },
                {
                  icon: BarChart3,
                  title: "Offline Support",
                  description: "Works completely offline with local models. Sync to cloud when online for backup.",
                  gradient: "from-green-500 to-green-600",
                  shadow: "shadow-green-500/20"
                },
                {
                  icon: FileCode,
                  title: "Custom Agents",
                  description: "Create specialized agents with custom prompts, tools, and personalities. No coding required.",
                  gradient: "from-teal-500 to-cyan-500",
                  shadow: "shadow-teal-500/20"
                },
                {
                  icon: Users,
                  title: "Multi-Model Support",
                  description: "Support for Llama, Mistral, Phi, and more. Plus integration with OpenAI, Anthropic, and other cloud providers.",
                  gradient: "from-cyan-500 to-emerald-500",
                  shadow: "shadow-cyan-500/20"
                }
              ].map((feature, index) => (
                <motion.div key={index} variants={fadeInUp}>
                  <Card className="h-full border border-border/50 hover:border-teal-500/30 transition-all duration-300 hover:shadow-lg group bg-card/50 backdrop-blur-sm overflow-hidden relative">
                    <div className="absolute inset-0 bg-gradient-to-br from-teal-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                    <CardHeader className="relative z-10">
                      <motion.div 
                        className={`flex h-14 w-14 items-center justify-center rounded-xl bg-gradient-to-br ${feature.gradient} text-white mb-4 shadow-lg ${feature.shadow} group-hover:scale-105 transition-transform duration-300`}
                        whileHover={{ rotate: 5 }}
                      >
                        <feature.icon className="h-7 w-7" />
                      </motion.div>
                      <CardTitle className="text-xl">{feature.title}</CardTitle>
                      <CardDescription className="text-base leading-relaxed">
                        {feature.description}
                      </CardDescription>
                    </CardHeader>
                  </Card>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="section py-24 relative">
        <div className="container">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.7 }}
            className="mx-auto max-w-3xl"
          >
            <Card className="border border-teal-500/20 bg-gradient-to-br from-teal-500/10 via-cyan-500/5 to-emerald-500/10 backdrop-blur-md overflow-hidden relative">
              {/* Animated border gradient */}
              <div className="absolute inset-0 rounded-lg">
                <div className="absolute inset-[-1px] rounded-lg bg-gradient-to-r from-teal-500/50 via-cyan-500/50 to-emerald-500/50 opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
              
              {/* Glowing orb */}
              <motion.div
                className="absolute -top-20 -right-20 w-40 h-40 bg-teal-500/20 rounded-full blur-3xl"
                animate={{
                  scale: [1, 1.2, 1],
                  opacity: [0.3, 0.5, 0.3],
                }}
                transition={{
                  duration: 4,
                  repeat: Infinity,
                  ease: 'easeInOut',
                }}
              />
              
              <CardHeader className="text-center space-y-4 relative z-10 py-12">
                <CardTitle className="text-3xl md:text-4xl font-bold">
                  Ready to Get Started?
                </CardTitle>
                <CardDescription className="text-lg text-muted-foreground">
                  Create your free account and start building AI agents in minutes.
                </CardDescription>
                <div className="pt-4">
                  <Button 
                    size="lg" 
                    className="text-lg px-10 bg-gradient-to-r from-teal-500 to-cyan-600 hover:from-teal-600 hover:to-cyan-700 shadow-lg shadow-teal-500/25 hover:shadow-xl hover:shadow-teal-500/30 transition-all group border-0" 
                    asChild
                  >
                    <Link href="/auth/sign-up">
                      Create Free Account
                      <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
                    </Link>
                  </Button>
                </div>
              </CardHeader>
            </Card>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border/40 py-8 backdrop-blur-sm bg-background/60 relative z-10">
        <div className="container text-center text-sm text-muted-foreground">
          <p>© 2026 Local AI Agent Platform. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
