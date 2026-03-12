/**
 * Sign Up Component
 * 
 * Client component for user registration.
 * Handles registration form submission with validation.
 */

'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useToast } from '@/hooks/use-toast';
import { useAuth } from '@/hooks/useAuth';
import { ThemeToggle } from '@/components/theme-toggle';
import { ArrowLeft } from 'lucide-react';
import styles from './SignUp.module.css';

export function SignUp() {
  const router = useRouter();
  const { toast } = useToast();
  const { register, isLoading, error, clearError } = useAuth({ requireAuth: false });
  
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    password: '',
    confirmPassword: '',
    full_name: '',
  });

  const [validationErrors, setValidationErrors] = useState<Record<string, string>>({});
  const [passwordByteLength, setPasswordByteLength] = useState(0);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value,
    });
    if (name === 'password') {
      setPasswordByteLength(new TextEncoder().encode(value).length);
    }
    if (error) clearError();
    if (validationErrors[name]) {
      setValidationErrors({
        ...validationErrors,
        [name]: '',
      });
    }
  };

  const validateForm = (): boolean => {
    const errors: Record<string, string> = {};

    if (!formData.email) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      errors.email = 'Email is invalid';
    }

    if (!formData.username) {
      errors.username = 'Username is required';
    } else if (formData.username.length < 3) {
      errors.username = 'Username must be at least 3 characters';
    } else if (!/^[a-zA-Z0-9_-]+$/.test(formData.username)) {
      errors.username = 'Username can only contain letters, numbers, hyphens, and underscores';
    }

    if (!formData.password) {
      errors.password = 'Password is required';
    } else if (formData.password.length < 8) {
      errors.password = 'Password must be at least 8 characters';
    } else if (!/(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/.test(formData.password)) {
      errors.password = 'Password must contain uppercase, lowercase, and number';
    } else if (new TextEncoder().encode(formData.password).length > 128) {
      errors.password = 'Password is too long; please use a shorter one';
    }

    if (formData.password !== formData.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match';
    }

    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    try {
      // eslint-disable-next-line @typescript-eslint/no-unused-vars
      const { confirmPassword, ...registrationData } = formData;
      
      await register(registrationData);
      
      toast({
        title: 'Account created!',
        description: 'Your account has been created successfully.',
      });
      
      setTimeout(() => router.push('/dashboard/models'), 1000);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Registration failed. Please try again.';
      toast({
        variant: 'destructive',
        title: 'Registration failed',
        description: errorMessage,
      });
    }
  };

  return (
    <div className={styles.container}>
      {/* Theme Toggle - Fixed Position */}
      <div className="fixed top-4 right-4 z-50">
        <ThemeToggle />
      </div>

      {/* Back Button */}
      <Link href="/" className="fixed top-4 left-4 z-50">
        <Button variant="ghost" size="icon" className="hover:bg-accent">
          <ArrowLeft className="h-5 w-5" />
        </Button>
      </Link>

      <div className={styles.wrapper}>
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <Card className={`${styles.card} backdrop-blur-sm bg-card/95 shadow-xl`}>
            <CardHeader className="space-y-1">
              <div className="flex items-center justify-center mb-4">
                <motion.div 
                  className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 text-white font-bold text-2xl shadow-lg"
                  whileHover={{ scale: 1.05, rotate: 5 }}
                >
                  AI
                </motion.div>
              </div>
              <CardTitle className="text-2xl text-center font-bold">
                Create an account
              </CardTitle>
              <CardDescription className="text-center">
                Enter your information to get started
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className={styles.form}>
                <div className={styles.formGroup}>
                  <Label htmlFor="email">
                    Email <span className={styles.required}>*</span>
                  </Label>
                  <Input
                    id="email"
                    name="email"
                    type="email"
                    placeholder="name@example.com"
                    required
                    autoComplete="email"
                    value={formData.email}
                    onChange={handleChange}
                    disabled={isLoading}
                    aria-invalid={!!validationErrors.email}
                    className="bg-background"
                  />
                  {validationErrors.email && (
                    <motion.span 
                      className={styles.fieldError} 
                      role="alert"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                    >
                      {validationErrors.email}
                    </motion.span>
                  )}
                </div>

                <div className={styles.formGroup}>
                  <Label htmlFor="username">
                    Username <span className={styles.required}>*</span>
                  </Label>
                  <Input
                    id="username"
                    name="username"
                    type="text"
                    placeholder="johndoe"
                    required
                    autoComplete="username"
                    value={formData.username}
                    onChange={handleChange}
                    disabled={isLoading}
                    aria-invalid={!!validationErrors.username}
                    className="bg-background"
                  />
                  {validationErrors.username && (
                    <motion.span 
                      className={styles.fieldError} 
                      role="alert"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                    >
                      {validationErrors.username}
                    </motion.span>
                  )}
                </div>

                <div className={styles.formGroup}>
                  <Label htmlFor="full_name">Full Name (Optional)</Label>
                  <Input
                    id="full_name"
                    name="full_name"
                    type="text"
                    placeholder="John Doe"
                    autoComplete="name"
                    value={formData.full_name}
                    onChange={handleChange}
                    disabled={isLoading}
                    className="bg-background"
                  />
                </div>

                <div className={styles.formGroup}>
                  <div className="flex items-center justify-between mb-2">
                    <Label htmlFor="password">
                      Password <span className={styles.required}>*</span>
                    </Label>
                    <span className="text-xs text-muted-foreground">
                      {passwordByteLength > 0 && (
                        <>
                          {passwordByteLength} bytes
                          {passwordByteLength > 100 && (
                            <span className="text-orange-500 ml-1">⚠️ Getting long</span>
                          )}
                        </>
                      )}
                    </span>
                  </div>
                  <Input
                    id="password"
                    name="password"
                    type="password"
                    placeholder="Create a strong password"
                    required
                    autoComplete="new-password"
                    value={formData.password}
                    onChange={handleChange}
                    disabled={isLoading}
                    aria-invalid={!!validationErrors.password}
                    className="bg-background"
                  />
                  {validationErrors.password && (
                    <motion.span 
                      className={styles.fieldError} 
                      role="alert"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                    >
                      {validationErrors.password}
                    </motion.span>
                  )}
                </div>

                <div className={styles.formGroup}>
                  <Label htmlFor="confirmPassword">
                    Confirm Password <span className={styles.required}>*</span>
                  </Label>
                  <Input
                    id="confirmPassword"
                    name="confirmPassword"
                    type="password"
                    placeholder="Re-enter your password"
                    required
                    autoComplete="new-password"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    disabled={isLoading}
                    aria-invalid={!!validationErrors.confirmPassword}
                    className="bg-background"
                  />
                  {validationErrors.confirmPassword && (
                    <motion.span 
                      className={styles.fieldError} 
                      role="alert"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                    >
                      {validationErrors.confirmPassword}
                    </motion.span>
                  )}
                </div>

                {error && (
                  <motion.div 
                    className={styles.error} 
                    role="alert"
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                  >
                    {error}
                  </motion.div>
                )}

                <Button
                  type="submit"
                  className="w-full bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 shadow-md hover:shadow-lg transition-all"
                  disabled={isLoading}
                >
                  {isLoading ? 'Creating account...' : 'Create Account'}
                </Button>
              </form>

              <div className={styles.divider}>
                <span>or</span>
              </div>

              <div className={styles.oauth}>
                <Button
                  type="button"
                  variant="outline"
                  className="w-full hover:bg-accent"
                  disabled={isLoading}
                >
                  <svg
                    className="mr-2 h-5 w-5"
                    viewBox="0 0 24 24"
                    fill="currentColor"
                  >
                    <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
                    <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
                    <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
                    <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
                  </svg>
                  Continue with Google
                </Button>
              </div>

              <p className={styles.footer}>
                Already have an account?{' '}
                <Link href="/auth/sign-in" className="text-primary hover:underline font-medium">
                  Sign in
                </Link>
              </p>

              <p className={styles.terms}>
                By creating an account, you agree to our{' '}
                <Link href="/terms" className="text-primary hover:underline">
                  Terms of Service
                </Link>{' '}
                and{' '}
                <Link href="/privacy" className="text-primary hover:underline">
                  Privacy Policy
                </Link>
                .
              </p>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </div>
  );
}
